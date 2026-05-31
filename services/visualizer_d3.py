from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from .clusterer import ClusterResult

DEFAULT_CLICK_COUNT_PATH = Path("data/index/click_count.json")
CLUSTER_COLORS = [
    "#FF7EAA", "#7D97F4", "#B7F5C2",
    "#9BA8F0", "#FFB3CC", "#A8E8B8",
    "#C4D4FF", "#FF9EC4",
]
MODALITY_SYMBOL = {"pdf": "circle", "note": "square", "code": "cross", "url": "diamond", "image": "triangle", "audio": "star"}


def _load_click_counts(path: Path) -> dict[str, int]:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _build_links(coords_2d: np.ndarray, labels: np.ndarray) -> list[dict]:
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import minimum_spanning_tree
    from sklearn.neighbors import NearestNeighbors

    links: list[dict] = []
    for label in sorted(set(labels)):
        if label == -1:
            continue
        idxs = [i for i, l in enumerate(labels) if l == label]
        if len(idxs) < 2:
            continue
        pts = coords_2d[idxs]
        dist = np.linalg.norm(pts[:, None] - pts[None, :], axis=-1)
        mst = minimum_spanning_tree(csr_matrix(dist)).toarray()
        for a in range(len(pts)):
            for b in range(len(pts)):
                if mst[a, b] > 0:
                    links.append({"source": idxs[a], "target": idxs[b], "type": "intra", "cluster": int(label)})

    valid = [i for i, l in enumerate(labels) if l != -1]
    if len(valid) >= 2:
        pts = coords_2d[valid]
        lbls = [int(labels[i]) for i in valid]
        k = min(4, len(valid))
        _, indices = NearestNeighbors(n_neighbors=k, metric="euclidean").fit(pts).kneighbors(pts)
        seen: set[tuple[int, int]] = set()
        for li, neighbors in enumerate(indices):
            gi = valid[li]
            for lj in neighbors[1:]:
                gj = valid[lj]
                if lbls[li] == lbls[lj]:
                    continue
                a, b = min(gi, gj), max(gi, gj)
                if (a, b) in seen:
                    continue
                seen.add((a, b))
                links.append({"source": gi, "target": gj, "type": "inter", "cluster": -1})
                break
    return links


def visualize_from_coords(
    files: list[dict],
    coords_2d: np.ndarray,
    result: ClusterResult,
    cluster_names: dict[int, str],
    output_path: str | Path = "data/graphs/lumos_graph.html",
    auto_open: bool = True,
    click_count_path: Path = DEFAULT_CLICK_COUNT_PATH,
    ws_url: str = "ws://127.0.0.1:8000/ws",
) -> Path:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    labels = result.labels
    counts = _load_click_counts(click_count_path)
    nodes: list[dict] = []
    for i, f in enumerate(files):
        label = int(labels[i])
        is_noise = label == -1
        color = "#1C1C2E" if is_noise else CLUSTER_COLORS[label % len(CLUSTER_COLORS)]
        source = f.get("source", "")
        nodes.append({
            "id": i, "name": f["name"],
            "modality": f.get("modality", "note"),
            "summary": f.get("summary", "") or "暂无摘要",
            "source": source, "cluster": label, "color": color,
            "x": float(coords_2d[i][0]), "y": float(coords_2d[i][1]),
            "clicks": counts.get(source, 0),
            "isNoise": is_noise,
            "symbol": MODALITY_SYMBOL.get(f.get("modality", "note"), "circle"),
            "mtime": f.get("mtime", ""),
        })

    links_data = _build_links(coords_2d, labels)
    html = _build_html(
        nodes_json=json.dumps(nodes, ensure_ascii=False),
        links_json=json.dumps(links_data, ensure_ascii=False),
        cluster_names_json=json.dumps({str(k): v for k, v in cluster_names.items()}, ensure_ascii=False),
        colors_json=json.dumps(CLUSTER_COLORS, ensure_ascii=False),
        n_clusters=result.n_clusters,
        granularity=result.granularity,
        ws_url=ws_url,
    )
    output_path.write_text(html, encoding="utf-8")
    print(f"  [Visualizer] 图谱已保存至 {output_path}")
    if auto_open:
        import webbrowser
        webbrowser.open(f"file://{output_path.resolve()}")
    return output_path


def _build_html(
    nodes_json: str, links_json: str, cluster_names_json: str,
    colors_json: str, n_clusters: int, granularity: float, ws_url: str,
) -> str:

    template = r'''<!DOCTYPE html>
<html lang="zh"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>LUMOS · 知识宇宙</title>
<script src="https://cdnjs.cloudflare.com/ajax/libs/d3/7.8.5/d3.min.js"></script>
<style>
/* ══════════════════════════════════════════════════════════════
   CALM TECHNOLOGY · 宁静认知系统
   深空背景 · 极光晕影 · 呼吸脉冲 · 柔和过渡
   ══════════════════════════════════════════════════════════════ */
:root{
  --space-deep: #0A0A14;
  --space-mid: #0C0C18;
  --lumos-sakura: #FF7EAA;
  --lumos-lavender: #7D97F4;
  --lumos-mint: #B7F5C2;
  --aurora-warm: rgba(255,126,170,0.28);
  --aurora-cool: rgba(125,151,244,0.22);
  --aurora-green: rgba(183,245,194,0.18);
  --aurora-purple: rgba(155,168,240,0.20);
  --aurora-magenta: rgba(255,158,196,0.18);
  --text-primary: #E8ECF5;
  --text-muted: rgba(232,236,245,0.45);
  --text-dim: rgba(232,236,245,0.22);
  --border-ghost: rgba(232,236,245,0.06);
  --card-bg: rgba(10,10,20,0.85);
}
*{margin:0;padding:0;box-sizing:border-box}
body{
  background:
    radial-gradient(ellipse at 18% 12%, rgba(125,151,244,0.08), transparent 42%),
    radial-gradient(ellipse at 82% 18%, rgba(183,245,194,0.07), transparent 38%),
    radial-gradient(ellipse at 20% 88%, rgba(255,126,170,0.06), transparent 40%),
    radial-gradient(ellipse at 86% 80%, rgba(255,158,196,0.05), transparent 36%),
    var(--space-deep);
  width:100vw;height:100vh;overflow:hidden;
  font-family:-apple-system,'PingFang SC','Noto Sans SC',sans-serif;
  color:var(--text-primary);
}

/* ── 原版动效：呼吸脉冲 ──────────────────────────────── */
@keyframes breathe{
  0%,100%{opacity:0.10;r:9}
  50%{opacity:0.38;r:15}
}
@keyframes breatheBright{
  0%,100%{opacity:0.18;r:13}
  50%{opacity:0.55;r:22}
}
@keyframes breatheCenter{
  0%,100%{opacity:0.25;r:16}
  50%{opacity:0.65;r:28}
}
.breathe-ring{fill:none;animation:breathe 3.2s ease-in-out infinite}
.breathe-ring-bright{fill:none;animation:breatheBright 2.8s ease-in-out infinite}
.breathe-ring-center{fill:none;animation:breatheCenter 2.4s ease-in-out infinite}

/* ── 原版动效：流光线 ────────────────────────────────── */
@keyframes flow{to{stroke-dashoffset:-20}}
.link-intra{animation:flow 1.8s linear infinite}
.link-inter{animation:flow 2.6s linear infinite}
.link-inter-glow{filter:drop-shadow(0 0 3px rgba(125,151,244,.35));animation:flow 3.2s linear infinite}

/* ── 原版动效：信号粒子 ──────────────────────────────── */
.signal-dot{filter:drop-shadow(0 0 6px rgba(155,214,234,.95))}
@keyframes sparkle{0%,100%{opacity:.15}50%{opacity:1}}
.sparkle-dot{animation:sparkle 1.6s ease-in-out infinite}

/* ── 宁静过渡系统 ──────────────────────────────────── */
#graph-container{
  position:fixed;inset:0;width:100vw;height:100vh;
  overflow:hidden;
}
#graph-container svg{
  position:absolute;top:0;left:0;
  width:100vw;height:100vh;display:block;
}

/* ── 工具提示 ──────────────────────────────────────── */
#tooltip{
  position:fixed;background:rgba(14,12,24,0.94);
  border:1px solid rgba(255,255,255,0.07);border-radius:10px;
  padding:12px 16px;pointer-events:none;opacity:0;
  transition:opacity 0.3s cubic-bezier(0.4,0,0.2,1);
  max-width:300px;z-index:100;color:var(--text-primary);font-size:13px;
  line-height:1.6;box-shadow:0 4px 24px rgba(0,0,0,0.5);
  backdrop-filter:blur(16px);
}
#tooltip.visible{opacity:1}

/* ── 左下角图例 ────────────────────────────────────── */
#legend{
  position:fixed;bottom:24px;left:24px;z-index:50;min-width:130px;
  background:var(--card-bg);border:1px solid var(--border-ghost);
  border-radius:10px;padding:10px 14px;backdrop-filter:blur(12px);
}
.legend-item{
  display:flex;align-items:center;gap:8px;padding:4px 6px;border-radius:6px;
  font-size:11px;color:var(--text-primary);cursor:pointer;
  transition:all 0.4s cubic-bezier(0.4,0,0.2,1);user-select:none;
}
.legend-item:hover{background:rgba(255,255,255,0.03)}
.legend-item.muted{color:var(--text-dim)}
.legend-item.muted .legend-dot{filter:grayscale(1);opacity:0.2}
.legend-dot{width:9px;height:9px;border-radius:50%;
  transition:all 0.4s cubic-bezier(0.4,0,0.2,1);flex-shrink:0}
.legend-check{font-size:9px;opacity:0.5;transition:opacity 0.4s}
.legend-item.muted .legend-check{opacity:0.15}

/* ── 时间轴渐变条 ──────────────────────────────────── */
#time-gradient{
  position:fixed;bottom:80px;left:50%;transform:translateX(-50%);
  display:none;align-items:center;gap:14px;z-index:45;
  background:var(--card-bg);border:1px solid var(--border-ghost);
  border-radius:20px;padding:6px 20px;font-size:10px;color:var(--text-muted);
  backdrop-filter:blur(8px);
}
#time-gradient .gradient-bar{
  width:220px;height:3px;border-radius:2px;
  background:linear-gradient(to right,#3a3050,#5a4a7a,#8a5a80,#c87840,#e8995a);
}

/* ── 模式指示器 ────────────────────────────────────── */
#mode-indicator{
  position:fixed;top:16px;right:16px;z-index:55;
  font-size:10px;font-family:'JetBrains Mono',monospace;
  color:var(--text-dim);opacity:0;pointer-events:none;
  transition:opacity 0.5s cubic-bezier(0.4,0,0.2,1);
}
#mode-indicator.show{opacity:0.3}

/* ── 节点状态 ──────────────────────────────────────── */
.node-muted .node-shape{opacity:0.08!important;transition:opacity 0.6s cubic-bezier(0.4,0,0.2,1)}
.node-muted .node-label{opacity:0.06!important;transition:opacity 0.6s cubic-bezier(0.4,0,0.2,1)}

/* ── Focus 信息面板 ────────────────────────────────── */
#focus-panel{
  position:fixed;top:32px;left:32px;z-index:60;
  width:340px;max-width:calc(100vw - 64px);
  background:linear-gradient(180deg,rgba(14,12,24,0.92),rgba(10,9,18,0.88));
  border:1px solid rgba(255,255,255,0.06);
  border-radius:14px;
  padding:22px 22px 20px;
  backdrop-filter:blur(20px);
  color:var(--text-primary);
  font-size:12.5px;line-height:1.6;
  box-shadow:0 8px 32px rgba(0,0,0,0.45);
  opacity:0;transform:translateX(-12px);pointer-events:none;
  transition:opacity 0.5s cubic-bezier(0.4,0,0.2,1),transform 0.5s cubic-bezier(0.4,0,0.2,1);
}
#focus-panel.show{opacity:1;transform:translateX(0);pointer-events:auto}
#focus-panel .fp-title{
  font-size:17px;font-weight:500;color:var(--text-primary);
  line-height:1.35;margin-bottom:10px;word-break:break-word;
}
#focus-panel .fp-badge{
  display:inline-flex;align-items:center;gap:6px;
  padding:3px 10px;border-radius:9999px;font-size:10.5px;
  font-family:'Barlow','Noto Sans SC',sans-serif;
  border:1px solid rgba(255,255,255,0.08);
  letter-spacing:0.3px;
}
#focus-panel .fp-badge-dot{width:6px;height:6px;border-radius:50%}
#focus-panel .fp-summary{
  margin-top:14px;padding-top:14px;
  border-top:1px solid rgba(255,255,255,0.05);
  color:var(--text-primary);opacity:0.78;font-size:12px;line-height:1.7;
  max-height:140px;overflow-y:auto;
}
#focus-panel .fp-summary::-webkit-scrollbar{width:3px}
#focus-panel .fp-summary::-webkit-scrollbar-thumb{background:rgba(255,255,255,0.1);border-radius:2px}
#focus-panel .fp-stats{
  margin-top:14px;padding-top:14px;
  border-top:1px solid rgba(255,255,255,0.05);
  display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px;
}
#focus-panel .fp-stat-label{font-size:10px;color:var(--text-muted);margin-bottom:3px}
#focus-panel .fp-stat-value{
  font-size:14px;color:var(--text-primary);font-family:'Barlow',sans-serif;
}
#focus-panel .fp-related{
  margin-top:14px;padding-top:14px;
  border-top:1px solid rgba(255,255,255,0.05);
}
#focus-panel .fp-related-title{
  font-size:10.5px;color:var(--text-muted);letter-spacing:0.4px;margin-bottom:8px;
}
#focus-panel .fp-related-item{
  display:flex;align-items:center;gap:8px;
  padding:6px 8px;margin:0 -8px;border-radius:6px;
  cursor:pointer;transition:background 0.25s cubic-bezier(0.4,0,0.2,1);
  font-size:11.5px;color:var(--text-primary);
}
#focus-panel .fp-related-item:hover{background:rgba(255,255,255,0.04)}
#focus-panel .fp-related-dot{width:5px;height:5px;border-radius:50%;flex-shrink:0}
#focus-panel .fp-related-name{flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
#focus-panel .fp-related-score{font-size:10px;color:var(--text-muted);font-family:'Barlow'}
#focus-panel .fp-source{
  margin-top:14px;padding-top:14px;
  border-top:1px solid rgba(255,255,255,0.05);
  font-size:10.5px;color:var(--text-muted);
  font-family:'JetBrains Mono',monospace;
  word-break:break-all;line-height:1.5;
}
</style></head><body>
<div id="graph-container"></div>
<div id="legend"></div>
<div id="tooltip"></div>
<div id="time-gradient"><span>30天前</span><div class="gradient-bar"></div><span>今日</span></div>
<div id="mode-indicator"></div>
<div id="focus-panel"></div>
<script>
(function(){
// ══════════════════════════════════════════════════════════════
// DATA & STATE
// ══════════════════════════════════════════════════════════════
const NODES = __NODES__;
const LINKS = __LINKS__;
const CLUSTER_NAMES = __CLUSTER_NAMES__;
const COLORS = __COLORS__;
const WS_URL = "__WS_URL__";

let currentMode = "outliner";
let hiddenClusters = new Set();
let focusNodeId = 0;
let svg = null;
let g = null;
let transitionTimer = null;
let modeLabelTimer = null;
let currentZoomK = 1;

function updateLeafLabelOpacity(){
  if(!svg)return;
  const labelOp=currentZoomK<=1.4?0:Math.min(1,(currentZoomK-1.4)/0.8);
  d3.select(svg).selectAll("g.node-group").each(function(){
    const sel=d3.select(this);
    const d=sel.datum();
    const ll=sel.select(".leaf-label");
    if(ll.empty())return;
    if(d&&hiddenClusters.has(d.cluster))ll.attr("opacity",0);
    else ll.attr("opacity",labelOp);
  });
}

const W = ()=>window.innerWidth;
const H = ()=>window.innerHeight;
const container = document.getElementById("graph-container");
const legendEl = document.getElementById("legend");
const tooltip = document.getElementById("tooltip");
const timeGradient = document.getElementById("time-gradient");
const modeIndicator = document.getElementById("mode-indicator");
const focusPanel = document.getElementById("focus-panel");
const symbolMap = {
  circle:d3.symbol().type(d3.symbolCircle).size(140),
  square:d3.symbol().type(d3.symbolSquare).size(140),
  cross:d3.symbol().type(d3.symbolCross).size(140),
  diamond:d3.symbol().type(d3.symbolDiamond).size(140),
  triangle:d3.symbol().type(d3.symbolTriangle).size(140),
  star:d3.symbol().type(d3.symbolStar).size(140)
};

// ── Tooltip ──────────────────────────────────────────
function showTooltip(e,n){
  const cn = CLUSTER_NAMES[String(n.cluster)]||"孤立点";
  const m = hiddenClusters.has(n.cluster)?" (已隐藏)":"";
  tooltip.innerHTML='<div style="font-weight:600">'+n.name+'</div>'
    +'<div style="color:#78746e;font-size:11px;margin-top:4px">'+n.summary+'</div>'
    +'<div style="font-size:10px;color:#5c4e42;margin-top:6px">'
    +n.modality+' · '+cn+m+' · 点击 '+n.clicks+' 次</div>';
  tooltip.classList.add("visible");
  let x=e.clientX+16,y=e.clientY+16;
  if(x+300>W())x=e.clientX-300;
  if(y+160>H())y=e.clientY-160;
  tooltip.style.left=x+"px";tooltip.style.top=y+"px";
}
function moveTooltip(e){
  let x=e.clientX+16,y=e.clientY+16;
  if(x+300>W())x=e.clientX-300;
  if(y+160>H())y=e.clientY-160;
  tooltip.style.left=x+"px";tooltip.style.top=y+"px";
}
function hideTooltip(){tooltip.classList.remove("visible");}

// ── 原版动效：光晕粒子 (drawScan) ────────────────────
function drawScan(scanLayer,node,clicks){
  scanLayer.selectAll(".scan-"+node.id).remove();
  const stars=Math.max(2,Math.min(24,Math.floor(Math.sqrt(Math.max(1,clicks))*4)));
  for(let i=0;i<stars;i++){
    const a=(Math.PI*2/stars)*i+(i%3)*0.17;
    const dist=14+(i%5)*4;
    const sx=node.sx+Math.cos(a)*dist,sy=node.sy+Math.sin(a)*dist;
    scanLayer.append("circle")
      .attr("class","scan-"+node.id+" sparkle-dot")
      .attr("cx",sx).attr("cy",sy)
      .attr("r",1.4+(i%3)*0.5)
      .attr("fill",node.color)
      .attr("opacity",0.2)
      .style("animation-delay",(i*0.08)+"s");
  }
}

// ── WebSocket ────────────────────────────────────────
let ws=null;
function connectWS(){
  ws=new WebSocket(WS_URL);
  ws.onmessage=evt=>{
    const msg=JSON.parse(evt.data);
    if(msg.type==="init"){
      Object.keys(msg.clicks).forEach(path=>{
        const n=NODES.find(x=>x.source===path);
        if(n)n.clicks=msg.clicks[path];
      });
    }
    if(msg.type==="click_ack"){
      const n=NODES.find(x=>x.source===msg.path);
      if(n)n.clicks=msg.click_count;
    }
  };
  ws.onclose=()=>setTimeout(connectWS,3000);
}
connectWS();

// ── Legend with Toggle ───────────────────────────────
function buildLegend(){
  legendEl.innerHTML="";
  const clusters=[...new Set(NODES.map(n=>n.cluster))].sort();
  clusters.forEach(c=>{
    const name=CLUSTER_NAMES[String(c)]||"孤立点";
    const color=c===-1?"#3A3530":COLORS[c%COLORS.length];
    const item=document.createElement("div");
    item.className="legend-item"+(hiddenClusters.has(c)?" muted":"");
    item.dataset.cluster=c;
    item.innerHTML='<div class="legend-dot" style="background:'+color+'"></div>'
      +'<span style="flex:1">'+name+'</span>'
      +'<span class="legend-check">'+(hiddenClusters.has(c)?"◯":"●")+'</span>';
    item.addEventListener("click",()=>toggleCluster(c));
    legendEl.appendChild(item);
  });
}
function toggleCluster(clusterId){
  if(hiddenClusters.has(clusterId))hiddenClusters.delete(clusterId);
  else hiddenClusters.add(clusterId);
  buildLegend();
  applyClusterVisibility();
}
function applyClusterVisibility(){
  if(!svg)return;
  const sel=d3.select(svg);
  // 节点 + 标签 + 节点组内的呼吸环
  sel.selectAll("g.node-group").each(function(d){
    if(!d||d.cluster===undefined)return;
    const el=d3.select(this);
    const muted=hiddenClusters.has(d.cluster);
    el.select(".node-shape").transition().duration(600).ease(d3.easeCubicInOut)
      .attr("opacity",muted?0.12:(d.isNoise?0.25:0.9));
    el.select(".node-label").transition().duration(600).ease(d3.easeCubicInOut)
      .attr("opacity",muted?0.08:(d.isNoise?0.3:0.85));
    // node-group 内的所有呼吸环（叶子节点光晕）
    el.selectAll(".breathe-ring,.breathe-ring-bright,.breathe-ring-center")
      .transition().duration(600)
      .attr("stroke-opacity",muted?0:null);
  });
  // 线条 (trunks/branches/inter)：基于 datum.cluster 或 source/target
  sel.selectAll("line.link").each(function(d){
    if(!d)return;
    const tr=d3.select(this).transition().duration(600);
    let muted=false;
    if(typeof d.cluster==="number"&&d.cluster>=0){
      muted=hiddenClusters.has(d.cluster);
    }else if(d.source!==undefined&&d.target!==undefined){
      const s=NODES[d.source],t=NODES[d.target];
      muted=s&&t&&(hiddenClusters.has(s.cluster)||hiddenClusters.has(t.cluster));
    }
    if(muted){tr.attr("stroke-opacity",0.02);}
    else{
      const op=d.type==="intra"?0.28:0.15;
      tr.attr("stroke-opacity",op);
    }
  });
  // 簇 hub 自身的呼吸环 + 实心点 + 标签（绑了 cluster-tag）
  sel.selectAll(".cluster-hub").each(function(){
    const el=d3.select(this);
    const cid=+el.attr("data-cluster");
    if(Number.isNaN(cid))return;
    const muted=hiddenClusters.has(cid);
    el.transition().duration(600).attr("opacity",muted?0.18:1);
  });
  // Outliner 缩放标签：mute 状态变化时同步
  updateLeafLabelOpacity();
}

// ── Focus 信息面板渲染 ─────────────────────────────
function renderFocusPanel(focusNode,related){
  if(!focusNode){focusPanel.classList.remove("show");return;}
  const cn=CLUSTER_NAMES[String(focusNode.cluster)]||"孤立点";
  const color=focusNode.color;
  // 计算时间
  let mtimeStr="—";
  if(focusNode.mtime){
    const d=new Date(focusNode.mtime);
    if(!isNaN(d.getTime())){
      const days=Math.floor((Date.now()-d.getTime())/86400000);
      if(days<=0)mtimeStr="今日";
      else if(days===1)mtimeStr="1 天前";
      else if(days<30)mtimeStr=days+" 天前";
      else if(days<365)mtimeStr=Math.floor(days/30)+" 月前";
      else mtimeStr=Math.floor(days/365)+" 年前";
    }
  }
  const modalityLabel={pdf:"PDF",note:"笔记",md:"Markdown",code:"代码",url:"链接",image:"图片",audio:"音频"}[focusNode.modality]||focusNode.modality;
  const sameCluster=NODES.filter(n=>n.cluster===focusNode.cluster&&n.id!==focusNode.id).length;
  const linkCount=LINKS.filter(l=>l.source===focusNode.id||l.target===focusNode.id).length;

  // 关联节点摘要 (取前 5)
  const topRelated=(related||[]).slice(0,5);

  // Build HTML
  const escapeHTML=s=>String(s||"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  let html=
    '<div class="fp-title">'+escapeHTML(focusNode.name)+'</div>'
    +'<div class="fp-badge" style="background:'+color+'18;color:'+color+';border-color:'+color+'40">'
    +'<span class="fp-badge-dot" style="background:'+color+'"></span>'+escapeHTML(cn)+'</div>'
    +'<div class="fp-summary">'+escapeHTML(focusNode.summary||"暂无摘要")+'</div>'
    +'<div class="fp-stats">'
    +'<div><div class="fp-stat-label">类型</div><div class="fp-stat-value">'+escapeHTML(modalityLabel)+'</div></div>'
    +'<div><div class="fp-stat-label">最近更新</div><div class="fp-stat-value">'+mtimeStr+'</div></div>'
    +'<div><div class="fp-stat-label">打开次数</div><div class="fp-stat-value">'+focusNode.clicks+'</div></div>'
    +'</div>';
  if(topRelated.length){
    html+='<div class="fp-related">'
      +'<div class="fp-related-title">相关碎片 · '+(sameCluster+linkCount)+' 个</div>';
    topRelated.forEach(item=>{
      const node=item.node||item;
      const score=item.score!==undefined?Math.round(item.score*100)+"%":"";
      html+='<div class="fp-related-item" data-node-id="'+node.id+'">'
        +'<span class="fp-related-dot" style="background:'+node.color+'"></span>'
        +'<span class="fp-related-name">'+escapeHTML(node.name)+'</span>'
        +(score?'<span class="fp-related-score">'+score+'</span>':'')
        +'</div>';
    });
    html+='</div>';
  }
  if(focusNode.source){
    html+='<div class="fp-source">'+escapeHTML(focusNode.source)+'</div>';
  }
  focusPanel.innerHTML=html;
  focusPanel.classList.add("show");

  // 关联节点点击 → 切换焦点 (用 morph)
  focusPanel.querySelectorAll(".fp-related-item").forEach(el=>{
    el.addEventListener("click",()=>{
      const id=+el.dataset.nodeId;
      if(!Number.isNaN(id))switchMode("focus",id);
    });
  });
}

// ── 宁静模式切换 (Fade Out → 重建 → Fade In) ───────
function switchMode(mode,nodeId){
  // Focus → Focus: 用 morph 过渡，不重建 SVG
  if(mode==="focus"&&currentMode==="focus"&&svg&&svg.__focusSwitch&&nodeId!==undefined&&nodeId!==null){
    svg.__focusSwitch(nodeId);
    return;
  }
  if(transitionTimer)clearTimeout(transitionTimer);
  if(modeLabelTimer)clearTimeout(modeLabelTimer);
  timeGradient.style.display="none";
  modeIndicator.classList.remove("show");
  // 离开 Focus → 隐藏面板
  if(mode!=="focus")focusPanel.classList.remove("show");

  // Fade out current
  const currentSvg=svg;
  if(currentSvg){
    currentSvg.style.transition="opacity 0.55s cubic-bezier(0.4,0,0.2,1)";
    currentSvg.style.opacity="0";
  }

  transitionTimer=setTimeout(()=>{
    if(currentSvg){currentSvg.remove();svg=null;g=null;}
    currentMode=mode;
    currentZoomK=1;
    if(nodeId!==undefined&&nodeId!==null)focusNodeId=nodeId;

    // Build new SVG
    const newSvg=d3.select(container).append("svg")
      .style("opacity","0")
      .style("transition","opacity 0.65s cubic-bezier(0.4,0,0.2,1)");
    svg=newSvg.node();

    switch(mode){
      case "outliner":renderOutliner(newSvg);break;
      case "focus":renderFocus(newSvg);break;
      case "latest":renderLatest(newSvg);break;
      case "timeline":renderTimeline(newSvg);break;
      default:renderOutliner(newSvg);
    }
    buildLegend();

    // Label
    const labels={outliner:"大纲模式",focus:"聚焦模式",latest:"最新模式",timeline:"时间轴模式"};
    modeIndicator.textContent=labels[mode]||"";
    modeIndicator.classList.add("show");
    modeLabelTimer=setTimeout(()=>modeIndicator.classList.remove("show"),2400);

    // Fade in
    requestAnimationFrame(()=>{
      requestAnimationFrame(()=>{newSvg.style("opacity","1");});
    });

    // Notify parent (Tab 同步 + 兼容旧消息名)
    if(window.parent!==window){
      window.parent.postMessage({type:"graphReady",mode:mode},"*");
      window.parent.postMessage({type:"modeChanged",mode:mode,nodeId:nodeId},"*");
    }
  },550);
}

// ══════════════════════════════════════════════════════════════
// MODE 1: OUTLINER — 中心根 → 簇枢纽 → 叶子节点围 hub 一圈
// 每个簇的所有叶子节点按角度均匀分布在 hub 周围一整圈
// (节点多时自动分内外双环)
// 脉冲随层级衰减: root 2.4s → cluster 3.2s → leaf 4.0s
// ══════════════════════════════════════════════════════════════
function renderOutliner(svgSel){
  // 缩放回调：放大时浮出叶子节点名
  // 阈值 k>1.4 开始淡入，k=2.2 完全显示
  svgSel.call(d3.zoom().scaleExtent([0.3,3]).on("zoom",e=>{
    svgSel.select("g").attr("transform",e.transform);
    currentZoomK=e.transform.k;
    updateLeafLabelOpacity();
  }));
  g=svgSel.append("g");
  const mainG=g;

  const cx=W()/2,cy=H()/2;
  const minDim=Math.min(W(),H());

  // Bucket nodes by cluster
  const clusterMap={};
  NODES.forEach(n=>{
    if(!clusterMap[n.cluster])clusterMap[n.cluster]=[];
    clusterMap[n.cluster].push(n);
  });
  const clusterIds=Object.keys(clusterMap).map(Number).filter(c=>c!==-1).sort((a,b)=>a-b);
  const N=clusterIds.length;

  // ── 层次感分配空间 ─────────────────────────────────
  // trunkR: 簇数越多越远（给叶子盘更多弧距），但有上下界
  const trunkR=Math.max(minDim*0.18,Math.min(minDim*0.34,minDim*(0.16+0.018*N)));
  // 相邻 hub 弧距 (等角分布)
  const arcDist=trunkR*Math.PI*2/Math.max(1,N);
  // 所有簇统一 leafR (花瓣等大)，留 24% 间隙避免相邻簇互撞
  const baseLeafR=Math.min(minDim*0.14,Math.max(28,arcDist*0.38));
  const meanSize=Math.max(1,NODES.length/Math.max(1,N));

  // 各簇枢纽（leafR 统一，少节点的簇用稍小的有效范围避免空荡）
  const hubs={};
  clusterIds.forEach((cid,i)=>{
    const angle=(i/N)*Math.PI*2-Math.PI/2;
    const n=clusterMap[cid].length;
    // 节点 < meanSize 时收紧 effectiveR 防止稀疏簇看着"空"
    const effectiveR=n>=meanSize
      ? baseLeafR
      : Math.max(20,baseLeafR*Math.sqrt(Math.max(0.35,n/meanSize)));
    hubs[cid]={
      x:cx+Math.cos(angle)*trunkR,
      y:cy+Math.sin(angle)*trunkR,
      angle:angle,
      cluster:cid,
      nodes:clusterMap[cid],
      leafR:baseLeafR,        // 用于标签定位 (所有簇等大)
      effectiveR:effectiveR,  // 用于节点散布范围
    };
  });

  // ── 层 2: 簇内"随机均匀分布"——force collision 散点 ─
  // (中心辐射主干已移除，避免"十字架"视觉)
  // 给每个簇跑一次 forceSimulation：
  // forceX/forceY 把节点拉向 hub；forceCollide 保证最小间距；
  // 自定义 bound force 把节点约束在 effectiveR 圆盘内。
  // 这样得到"看上去随机、但不撞、不杂乱"的分布。
  Object.values(hubs).forEach(h=>{
    const n=h.nodes.length;
    // 每节点应得的最小间距：圆盘面积 / 节点数 → 单位面积 √π·R/√n
    const idealSpacing=Math.max(9,h.effectiveR*1.55/Math.sqrt(Math.max(1,n)));
    // 初始位置：极坐标均匀面积分布 (sqrt(rand) for uniform density)
    // 用确定性 seed 让每次刷新位置稳定（id*1.7 哈希）
    const pts=h.nodes.map((node,j)=>{
      const rnd1=(Math.sin(node.id*12.9898+h.cluster*78.233)*43758.5453)%1;
      const rnd2=(Math.sin(node.id*39.346+h.cluster*23.713)*12345.6789)%1;
      const a=(Math.abs(rnd1))*Math.PI*2;
      const r=h.effectiveR*0.85*Math.sqrt(Math.abs(rnd2));
      return {n:node,x:h.x+Math.cos(a)*r,y:h.y+Math.sin(a)*r};
    });
    const sim=d3.forceSimulation(pts)
      .force("x",d3.forceX(h.x).strength(0.09))
      .force("y",d3.forceY(h.y).strength(0.09))
      .force("collide",d3.forceCollide(idealSpacing/2).strength(0.92))
      .force("bound",()=>{
        // 把跑出 effectiveR 的节点拉回圆盘内
        pts.forEach(p=>{
          const dx=p.x-h.x,dy=p.y-h.y;
          const d=Math.sqrt(dx*dx+dy*dy);
          if(d>h.effectiveR){
            const k=h.effectiveR/d;
            p.x=h.x+dx*k;
            p.y=h.y+dy*k;
          }
        });
      })
      .stop();
    for(let k=0;k<180;k++)sim.tick();
    // 写回坐标
    pts.forEach(p=>{p.n._ox=p.x;p.n._oy=p.y;});
  });
  // 不画 hub→leaf 辐条，避免和随机分布冲突造成"乱"

  // ── 层 3: 节点 ────────────────────────────────────
  const scanLayer=mainG.append("g");
  const nodeG=mainG.append("g");

  // 根节点: 轻量小核 (低调，让位给簇)
  nodeG.append("circle").attr("cx",cx).attr("cy",cy).attr("r",14)
    .attr("fill","none").attr("stroke","rgba(232,153,90,0.18)")
    .attr("stroke-width",1).attr("class","breathe-ring")
    .style("animation-duration","3.6s").style("animation-delay","0s");
  nodeG.append("circle").attr("cx",cx).attr("cy",cy).attr("r",3)
    .attr("fill","rgba(232,153,90,0.85)")
    .style("filter","drop-shadow(0 0 8px rgba(232,153,90,0.55))");
  nodeG.append("text").attr("x",cx).attr("y",cy+22)
    .attr("text-anchor","middle").attr("fill","var(--text-muted)")
    .attr("font-size","10px").attr("opacity",0.55).attr("letter-spacing","0.4px")
    .text("知识库");

  // 簇枢纽：按簇规模做层次（大簇核更大、光晕更强）
  clusterIds.forEach(cid=>{
    const h=hubs[cid];
    const color=COLORS[cid%COLORS.length];
    const muted=hiddenClusters.has(cid);
    const n=h.nodes.length;
    const sizeRatio=Math.sqrt(n/meanSize);
    // 核心 r = 3.5~7，呼吸环 r = 9~16
    const coreR=Math.max(3.5,Math.min(7,4+sizeRatio*1.6));
    const ringR=Math.max(9,Math.min(16,coreR*2.3));
    const haloOpacity=Math.min(0.55,0.30+sizeRatio*0.10);

    const hubG=nodeG.append("g")
      .attr("class","cluster-hub")
      .attr("data-cluster",cid)
      .attr("opacity",muted?0.18:1);
    hubG.append("circle").attr("cx",h.x).attr("cy",h.y).attr("r",ringR)
      .attr("fill","none").attr("stroke",color)
      .attr("stroke-opacity",haloOpacity).attr("stroke-width",1.3)
      .attr("class","breathe-ring-bright")
      .style("animation-delay",((cid*0.37)%2.8)+"s");
    hubG.append("circle").attr("cx",h.x).attr("cy",h.y).attr("r",coreR)
      .attr("fill",color).attr("opacity",0.92)
      .style("filter","drop-shadow(0 0 "+(8+sizeRatio*4)+"px "+color+")");
    // hub 标签：放在朝外方向，距离 = 叶子环 + 16 (大簇 +18)
    const labelOffset=h.leafR+16+sizeRatio*2;
    const lx=h.x+Math.cos(h.angle)*labelOffset;
    const ly=h.y+Math.sin(h.angle)*labelOffset+(Math.sin(h.angle)>0?6:-2);
    hubG.append("text").attr("x",lx).attr("y",ly)
      .attr("text-anchor","middle").attr("fill",color)
      .attr("font-size",(10.5+sizeRatio*1.2)+"px")
      .attr("font-weight","500")
      .attr("opacity",0.88)
      .text(CLUSTER_NAMES[String(cid)]||"簇"+cid);
    // 子项数小标 (在标签下方淡淡显示)
    hubG.append("text").attr("x",lx).attr("y",ly+13)
      .attr("text-anchor","middle").attr("fill",color)
      .attr("font-size","9px").attr("opacity",0.45)
      .attr("font-family","'Barlow',sans-serif")
      .text(n+" 项");
  });

  // 叶子节点：星点风格，无标签 (hover 走 tooltip)
  Object.values(hubs).forEach(h=>{
    h.nodes.forEach((n,j)=>{
      const op=hiddenClusters.has(n.cluster)?0.12:(n.isNoise?0.25:0.88);
      const ng=nodeG.append("g").attr("class","node-group").datum(n)
        .style("cursor","pointer");
      // 光晕环 (随机延迟，制造繁星感)
      ng.append("circle").attr("cx",n._ox).attr("cy",n._oy).attr("r",5)
        .attr("fill","none").attr("stroke",n.color)
        .attr("stroke-opacity",hiddenClusters.has(n.cluster)?0:0.20)
        .attr("stroke-width",0.7)
        .attr("class","breathe-ring")
        .style("animation-duration","4s")
        .style("animation-delay",((j*0.41+h.cluster*0.7)%4)+"s");
      ng.append("circle").attr("cx",n._ox).attr("cy",n._oy).attr("r",2.6)
        .attr("class","node-shape")
        .attr("fill",n.color).attr("opacity",op)
        .attr("stroke","rgba(255,255,255,0.10)").attr("stroke-width",0.4)
        .style("filter","drop-shadow(0 0 3px "+n.color+"55)");
      // 叶子标签：默认 opacity 0，缩放阈值控制淡入
      // 朝外定位避开同簇邻居
      const outAng=Math.atan2(n._oy-h.y,n._ox-h.x);
      const lx=n._ox+Math.cos(outAng)*5;
      const ly=n._oy+Math.sin(outAng)*5+(Math.sin(outAng)>=0?7:-3);
      ng.append("text")
        .attr("class","leaf-label")
        .attr("x",lx).attr("y",ly)
        .attr("text-anchor",Math.cos(outAng)<-0.3?"end":(Math.cos(outAng)>0.3?"start":"middle"))
        .attr("fill",n.color)
        .attr("font-size","6px")
        .attr("opacity",0)
        .style("pointer-events","none")
        .style("paint-order","stroke")
        .style("stroke","rgba(5,4,16,0.85)")
        .style("stroke-width","2px")
        .text(n.name);
      ng.on("mouseover",(e)=>showTooltip(e,n))
        .on("mousemove",moveTooltip).on("mouseout",hideTooltip)
        .on("click",(e)=>{e.stopPropagation();switchMode("focus",n.id);});
      if(n.clicks>0){
        drawScan(scanLayer,{sx:n._ox,sy:n._oy,id:n.id,color:n.color},n.clicks);
      }
    });
  });

  // 噪声点: 散布在外圈，不参与簇结构
  if(clusterMap[-1]){
    const outerR=Math.min(W(),H())*0.46;
    clusterMap[-1].forEach((n,i)=>{
      const ang=(i/clusterMap[-1].length)*Math.PI*2;
      const r=outerR*(0.85+Math.sin(i*1.3)*0.12);
      const nx=cx+Math.cos(ang)*r,ny=cy+Math.sin(ang)*r;
      const ng=nodeG.append("g").attr("class","node-group").datum(n)
        .style("cursor","pointer");
      ng.append("circle").attr("cx",nx).attr("cy",ny).attr("r",2.2)
        .attr("class","node-shape")
        .attr("fill","#3A3530").attr("opacity",0.35);
      ng.on("mouseover",(e)=>showTooltip(e,n))
        .on("mousemove",moveTooltip).on("mouseout",hideTooltip)
        .on("click",(e)=>{e.stopPropagation();switchMode("focus",n.id);});
    });
  }
}

// ══════════════════════════════════════════════════════════════
// MODE 2: FOCUS — Ego-Network 单层放射爆炸
// 中心节点超强光晕，关联节点单层散开按相关性距离排布
// 完全屏蔽 unrelated，无任何干扰点
// 切换焦点用 350ms morph 过渡，不重建 SVG
// ══════════════════════════════════════════════════════════════
function renderFocus(svgSel){
  svgSel.call(d3.zoom().scaleExtent([0.3,3]).on("zoom",e=>{
    svgSel.select("g").attr("transform",e.transform);
  }));
  g=svgSel.append("g");
  const mainG=g;
  // 中心右移 ~190px 让出左侧信息面板空间 (窄屏退化为正中)
  const panelOffset=W()>900?190:0;
  const cx=W()/2+panelOffset/2,cy=H()/2;
  const maxR=Math.min(W()-panelOffset-80,H())*0.42;

  function computeLayout(focusNode){
    // 相关性评分: 同簇=1.0, 有 link=0.85, 其它=0
    const scores=new Map();
    NODES.forEach(n=>{
      if(n.id===focusNode.id)return;
      let s=0;
      if(n.cluster===focusNode.cluster&&n.cluster!==-1)s=Math.max(s,1.0);
      scores.set(n.id,s);
    });
    LINKS.forEach(l=>{
      let other=null;
      if(l.source===focusNode.id)other=l.target;
      else if(l.target===focusNode.id)other=l.source;
      if(other!==null){
        const cur=scores.get(other)||0;
        scores.set(other,Math.max(cur,l.type==="intra"?0.95:0.7));
      }
    });
    const related=[];
    scores.forEach((s,id)=>{if(s>0)related.push({node:NODES[id],score:s});});
    related.sort((a,b)=>b.score-a.score);

    // 单层放射: 距离 = (1-score) * maxR, 在 0~2π 范围 jitter 分布
    const positions=new Map();
    const n=related.length;
    related.forEach((item,i)=>{
      const angle=(i/Math.max(1,n))*Math.PI*2+(Math.sin(i*1.7)*0.15);
      const r=90+(1-item.score)*(maxR-90)+(Math.cos(i*2.3)*12);
      positions.set(item.node.id,{
        x:cx+Math.cos(angle)*r,
        y:cy+Math.sin(angle)*r,
        score:item.score
      });
    });
    return {related:related.map(r=>r.node),relatedScored:related,positions};
  }

  let focusNode=NODES[focusNodeId]||NODES[0];
  let layout=computeLayout(focusNode);
  renderFocusPanel(focusNode,layout.relatedScored);

  // ── 中心三层超强光晕 [88,56,30] ───────────────────
  const haloG=mainG.append("g");
  const halo1=haloG.append("circle").attr("cx",cx).attr("cy",cy).attr("r",88)
    .attr("fill","none").attr("stroke",focusNode.color)
    .attr("stroke-opacity",0.10).attr("stroke-width",1.5)
    .attr("class","breathe-ring-center").style("animation-delay","0s");
  const halo2=haloG.append("circle").attr("cx",cx).attr("cy",cy).attr("r",56)
    .attr("fill","none").attr("stroke",focusNode.color)
    .attr("stroke-opacity",0.20).attr("stroke-width",2)
    .attr("class","breathe-ring-bright").style("animation-delay","0.4s");
  const halo3=haloG.append("circle").attr("cx",cx).attr("cy",cy).attr("r",30)
    .attr("fill","none").attr("stroke",focusNode.color)
    .attr("stroke-opacity",0.35).attr("stroke-width",1.6)
    .attr("class","breathe-ring").style("animation-delay","0.8s");

  // ── 放射连线 ────────────────────────────────────
  const linkG=mainG.append("g");

  // ── 中心节点 ────────────────────────────────────
  const centerG=mainG.append("g");
  const centerDot=centerG.append("circle").attr("cx",cx).attr("cy",cy).attr("r",14)
    .attr("fill",focusNode.color).attr("opacity",0.95)
    .style("filter","drop-shadow(0 0 36px "+focusNode.color+") drop-shadow(0 0 12px "+focusNode.color+")");
  const centerLabel=centerG.append("text").attr("x",cx).attr("y",cy-26)
    .attr("text-anchor","middle").attr("fill",focusNode.color)
    .attr("font-size","13px").attr("font-weight","600").text(focusNode.name);
  const centerMeta=centerG.append("text").attr("x",cx).attr("y",cy+32)
    .attr("text-anchor","middle").attr("fill","var(--text-muted)")
    .attr("font-size","10px")
    .text(focusNode.modality+" · 点击 "+focusNode.clicks+" 次");

  // ── sparkle 光环 ───────────────────────────────
  const scanLayer=mainG.append("g");
  if(focusNode.clicks>0){
    drawScan(scanLayer,{sx:cx,sy:cy,id:focusNode.id,color:focusNode.color},focusNode.clicks);
  }

  // ── 关联节点 ────────────────────────────────────
  const ringG=mainG.append("g");

  function drawSatellites(){
    // 连线
    const lines=linkG.selectAll("line").data(layout.related,d=>d.id);
    lines.exit().transition().duration(350).attr("stroke-opacity",0).remove();
    const linesEnter=lines.enter().append("line")
      .attr("class","link").datum(d=>({cluster:d.cluster,type:"intra",source:focusNode.id,target:d.id}))
      .attr("x1",cx).attr("y1",cy)
      .attr("x2",cx).attr("y2",cy)
      .attr("stroke",d=>d.color)
      .attr("stroke-opacity",0)
      .attr("stroke-width",0.7).attr("stroke-dasharray","3 9");
    linesEnter.merge(lines).each(function(d){
      const p=layout.positions.get(d.id);
      if(!p)return;
      d3.select(this).transition().duration(450).ease(d3.easeCubicInOut)
        .attr("x1",cx).attr("y1",cy).attr("x2",p.x).attr("y2",p.y)
        .attr("stroke-opacity",hiddenClusters.has(d.cluster)?0.03:(0.08+p.score*0.20));
    });

    // 节点
    const sats=ringG.selectAll("g.node-group").data(layout.related,d=>d.id);
    sats.exit().transition().duration(350).style("opacity",0).remove();
    const satsEnter=sats.enter().append("g")
      .attr("class","node-group").style("cursor","pointer")
      .style("opacity",0);
    satsEnter.append("circle").attr("class","node-shape")
      .attr("cx",cx).attr("cy",cy).attr("r",5)
      .attr("fill",d=>d.color)
      .attr("stroke","rgba(255,255,255,0.1)").attr("stroke-width",0.5);
    satsEnter.append("text").attr("class","node-label")
      .attr("text-anchor","middle").attr("font-size","8px");
    satsEnter.on("mouseover",(e,d)=>showTooltip(e,d))
      .on("mousemove",moveTooltip).on("mouseout",hideTooltip)
      .on("click",(e,d)=>{e.stopPropagation();switchFocus(d.id);});

    const merged=satsEnter.merge(sats);
    merged.each(function(d){
      const p=layout.positions.get(d.id);
      if(!p)return;
      const op=hiddenClusters.has(d.cluster)?0.12:(0.45+p.score*0.5);
      const sel=d3.select(this);
      sel.datum(d);
      sel.transition().duration(450).ease(d3.easeCubicInOut).style("opacity",1);
      sel.select(".node-shape").transition().duration(450).ease(d3.easeCubicInOut)
        .attr("cx",p.x).attr("cy",p.y)
        .attr("r",3.5+p.score*3)
        .attr("opacity",op);
      sel.select(".node-label").transition().duration(450).ease(d3.easeCubicInOut)
        .attr("x",p.x).attr("y",p.y-10)
        .attr("fill",d.color)
        .attr("opacity",hiddenClusters.has(d.cluster)?0.06:(0.35+p.score*0.5))
        .text(d.name);
    });
  }
  drawSatellites();

  // 焦点切换: 350ms morph (不重建 SVG)
  function switchFocus(newId){
    const newNode=NODES[newId];if(!newNode)return;
    focusNode=newNode;focusNodeId=newId;
    layout=computeLayout(focusNode);

    halo1.transition().duration(450).ease(d3.easeCubicInOut).attr("stroke",focusNode.color);
    halo2.transition().duration(450).ease(d3.easeCubicInOut).attr("stroke",focusNode.color);
    halo3.transition().duration(450).ease(d3.easeCubicInOut).attr("stroke",focusNode.color);
    centerDot.transition().duration(450).ease(d3.easeCubicInOut)
      .attr("fill",focusNode.color)
      .style("filter","drop-shadow(0 0 36px "+focusNode.color+") drop-shadow(0 0 12px "+focusNode.color+")");
    centerLabel.transition().duration(450).ease(d3.easeCubicInOut)
      .attr("fill",focusNode.color).text(focusNode.name);
    centerMeta.text(focusNode.modality+" · 点击 "+focusNode.clicks+" 次");

    scanLayer.selectAll("*").remove();
    if(focusNode.clicks>0){
      drawScan(scanLayer,{sx:cx,sy:cy,id:focusNode.id,color:focusNode.color},focusNode.clicks);
    }
    drawSatellites();
    renderFocusPanel(focusNode,layout.relatedScored);

    // 通知 React 父级 (Tab 高亮同步)
    if(window.parent!==window){
      window.parent.postMessage({type:"modeChanged",mode:"focus",nodeId:newId},"*");
    }
  }

  // 暴露给外部 switchMode 调用
  svgSel.node().__focusSwitch=switchFocus;
}

// ══════════════════════════════════════════════════════════════
// MODE 3: LATEST — 时间驱动热力散点
// 位置纯由时间决定: x = recency 时间轴 + cluster 偏移
//                  y = collision force jitter
// 颜色纯由时间决定: 越新 → 暖橙/金, 越久 → 紫/蓝隐入背景
// 无连线，底部极光时间梯度条
// ══════════════════════════════════════════════════════════════
function renderLatest(svgSel){
  svgSel.call(d3.zoom().scaleExtent([0.3,3]).on("zoom",e=>{
    svgSel.select("g").attr("transform",e.transform);
  }));
  g=svgSel.append("g");
  const mainG=g;
  timeGradient.style.display="flex";

  const margin={top:70,right:90,bottom:120,left:90};
  const innerW=W()-margin.left-margin.right;
  const innerH=H()-margin.top-margin.bottom;

  function getDays(n){
    if(!n.mtime)return 999;
    const d=new Date(n.mtime);
    if(isNaN(d.getTime()))return 999;
    return(Date.now()-d.getTime())/86400000;
  }

  const daysAgo=NODES.map(getDays);
  const maxDays=Math.min(Math.max(...daysAgo,1),365);

  // 极光时间冷暖渐变 (紫蓝 → 暖橙金)
  const warmth=d3.scaleLinear()
    .domain([0,0.25,0.55,0.8,1])
    .range(["#3a3050","#5a4a7a","#8a5a80","#c87840","#f0b060"])
    .clamp(true);

  // 簇偏移 (避免完全重叠成一团，但 cluster 信息只用作 y 微调)
  const clusterIds=[...new Set(NODES.map(n=>n.cluster))].sort();
  const clusterYOffset={};
  clusterIds.forEach((cid,i)=>{
    clusterYOffset[cid]=((i/Math.max(1,clusterIds.length-1))-0.5)*innerH*0.6;
  });

  // 初始位置: x = recency, y = clusterOffset + jitter
  const cy0=margin.top+innerH/2;
  const placed=NODES.map(n=>{
    const days=getDays(n);
    const recency=1-Math.min(days,maxDays)/maxDays;
    return {
      n:n,
      recency:recency,
      tx:margin.left+innerW*(0.08+0.84*recency),
      ty:cy0+clusterYOffset[n.cluster]+(Math.sin(n.id*1.7)*innerH*0.08)
    };
  });

  // Collision force 散开重叠
  const sim=d3.forceSimulation(placed.map(p=>({...p,x:p.tx,y:p.ty})))
    .force("x",d3.forceX(d=>d.tx).strength(0.45))
    .force("y",d3.forceY(d=>d.ty).strength(0.18))
    .force("collide",d3.forceCollide(d=>3+d.recency*5).strength(0.85))
    .stop();
  for(let i=0;i<160;i++)sim.tick();
  const layout=sim.nodes();

  const scanLayer=mainG.append("g");
  const nodeG=mainG.append("g");

  layout.forEach(p=>{
    const n=p.n,rec=p.recency;
    const color=warmth(rec);
    const opacity=0.15+rec*0.78;
    const radius=2.2+rec*5.8;
    const nx=p.x,ny=p.y;

    const ng=nodeG.append("g").attr("class","node-group").datum(n).style("cursor","pointer");
    // 高 recency 节点带光晕环
    if(rec>0.4){
      ng.append("circle").attr("cx",nx).attr("cy",ny).attr("r",radius*1.9)
        .attr("fill","none").attr("stroke",color)
        .attr("stroke-opacity",rec*0.22)
        .attr("stroke-width",1).attr("class","breathe-ring")
        .style("animation-delay",((n.id*0.31+rec*2)%3)+"s");
    }
    ng.append("circle").attr("cx",nx).attr("cy",ny)
      .attr("r",radius)
      .attr("class","node-shape")
      .attr("fill",color)
      .attr("opacity",hiddenClusters.has(n.cluster)?0.12:opacity)
      .style("filter",rec>0.5?"drop-shadow(0 0 "+(5+rec*16)+"px "+color+")":"none");
    if(rec>0.45){
      ng.append("text").attr("x",nx).attr("y",ny-9)
        .attr("class","node-label")
        .attr("text-anchor","middle").attr("fill",color)
        .attr("font-size","7px")
        .attr("opacity",hiddenClusters.has(n.cluster)?0.08:rec*0.7)
        .text(n.name);
    }
    ng.on("mouseover",(e)=>showTooltip(e,n))
      .on("mousemove",moveTooltip).on("mouseout",hideTooltip)
      .on("click",(e)=>{e.stopPropagation();switchMode("focus",n.id);});

    if(n.clicks>0){
      drawScan(scanLayer,{sx:nx,sy:ny,id:n.id,color:color},n.clicks);
    }
  });
}

// ══════════════════════════════════════════════════════════════
// MODE 4: TIMELINE — 月份星团 + 月增量趋势
// 上半: 按月聚成紧凑圆形星团 (force collision 防重叠)
// 下半: 各分类月增量曲线 + 面积填充
// 无连线
// ══════════════════════════════════════════════════════════════
function renderTimeline(svgSel){
  g=svgSel.append("g");
  const mainG=g;

  const margin={top:40,right:50,bottom:200,left:60};
  const swarmH=H()*0.40;
  const chartTop=margin.top+swarmH+30;
  const chartBottom=H()-60;

  // ── Month bins ─────────────────────────────────
  const now=new Date();
  const months=[],monthKeys=[];
  for(let i=5;i>=0;i--){
    const d=new Date(now.getFullYear(),now.getMonth()-i,1);
    months.push({label:(d.getMonth()+1)+"月",year:d.getFullYear(),month:d.getMonth(),
      key:d.getFullYear()*12+d.getMonth()});
    monthKeys.push(d.getFullYear()*12+d.getMonth());
  }

  function getMonthKey(n){
    if(!n.mtime)return monthKeys[0];
    const d=new Date(n.mtime);
    if(isNaN(d.getTime()))return monthKeys[0];
    return d.getFullYear()*12+d.getMonth();
  }

  const bins={};monthKeys.forEach(k=>bins[k]=[]);
  NODES.forEach(n=>{
    const k=getMonthKey(n);
    if(bins[k]!==undefined)bins[k].push(n);
    else{
      const nearest=monthKeys.reduce((a,b)=>Math.abs(b-k)<Math.abs(a-k)?b:a);
      if(!bins[nearest])bins[nearest]=[];
      bins[nearest].push(n);
    }
  });

  const xScale=d3.scalePoint().domain(months.map((_,i)=>i))
    .range([margin.left,W()-margin.right]).padding(0.5);

  // ── 上半: 紧凑圆形星团 (force collision) ──────
  const swarmG=mainG.append("g");
  const scanLayer=mainG.append("g");
  const swarmCY=margin.top+swarmH/2;
  const swarmMaxR=Math.min(swarmH*0.42,xScale.step()*0.42);

  months.forEach((m,i)=>{
    const bx=xScale(i);
    const binNodes=bins[m.key]||[];
    // 初始: 在 (bx, swarmCY) 周围 jitter
    const sim=d3.forceSimulation(binNodes.map((n,j)=>({
      n:n,
      x:bx+(Math.cos(j*1.7)*8),
      y:swarmCY+(Math.sin(j*1.7)*8)
    })))
      .force("x",d3.forceX(bx).strength(0.28))
      .force("y",d3.forceY(swarmCY).strength(0.28))
      .force("collide",d3.forceCollide(4.2).strength(0.95))
      .force("bound",alpha=>{
        // 限制在以 (bx, swarmCY) 为中心、半径 swarmMaxR 的圆内
        sim.nodes().forEach(p=>{
          const dx=p.x-bx,dy=p.y-swarmCY;
          const d=Math.sqrt(dx*dx+dy*dy);
          if(d>swarmMaxR){
            const k=swarmMaxR/d;
            p.x=bx+dx*k;
            p.y=swarmCY+dy*k;
          }
        });
      })
      .stop();
    for(let k=0;k<180;k++)sim.tick();
    const placed=sim.nodes();

    placed.forEach(p=>{
      const n=p.n;
      const muted=hiddenClusters.has(n.cluster);
      const ng=swarmG.append("g").attr("class","node-group").datum(n).style("cursor","pointer");
      // 月份内的呼吸光环 (淡淡的)
      ng.append("circle").attr("cx",p.x).attr("cy",p.y).attr("r",5.5)
        .attr("fill","none").attr("stroke",n.color)
        .attr("stroke-opacity",muted?0:0.18)
        .attr("stroke-width",0.7).attr("class","breathe-ring")
        .style("animation-delay",((n.id*0.29)%3.2)+"s");
      ng.append("circle").attr("cx",p.x).attr("cy",p.y).attr("r",3.4)
        .attr("class","node-shape")
        .attr("fill",n.color)
        .attr("opacity",muted?0.12:(n.isNoise?0.22:0.88))
        .attr("stroke","rgba(255,255,255,0.06)").attr("stroke-width",0.4);
      ng.on("mouseover",(e)=>showTooltip(e,n))
        .on("mousemove",moveTooltip).on("mouseout",hideTooltip)
        .on("click",(e)=>{e.stopPropagation();switchMode("focus",n.id);});
      if(n.clicks>0){
        drawScan(scanLayer,{sx:p.x,sy:p.y,id:n.id,color:n.color},n.clicks);
      }
    });

    // 月份标签
    swarmG.append("text").attr("x",bx).attr("y",margin.top+swarmH+18)
      .attr("text-anchor","middle").attr("fill","var(--text-muted)")
      .attr("font-size","11px").text(m.label);
    // 文件计数
    swarmG.append("text").attr("x",bx).attr("y",margin.top+swarmH+34)
      .attr("text-anchor","middle").attr("fill","var(--text-dim)")
      .attr("font-size","9px").text(binNodes.length+" 件");
  });

  // 月份基线
  swarmG.append("line")
    .attr("x1",margin.left).attr("x2",W()-margin.right)
    .attr("y1",margin.top+swarmH+4).attr("y2",margin.top+swarmH+4)
    .attr("stroke","rgba(255,255,255,0.04)").attr("stroke-width",1)
    .attr("stroke-dasharray","2 6");

  // ── 下半: 月增量趋势 (各 cluster 曲线) ────────
  const clusterIds=[...new Set(NODES.map(n=>n.cluster))].filter(c=>c!==-1).sort();
  const monthDeltas=clusterIds.map(cid=>
    months.map(m=>(bins[m.key]||[]).filter(n=>n.cluster===cid).length)
  );
  const maxDelta=Math.max(1,...monthDeltas.flat());

  const chartY=d3.scaleLinear().domain([0,maxDelta*1.15]).range([chartBottom,chartTop]);
  const lineX=d3.scalePoint().domain(months.map((_,i)=>i))
    .range([margin.left,W()-margin.right]).padding(0.5);
  const chartG=mainG.append("g");

  clusterIds.forEach((cid,k)=>{
    const muted=hiddenClusters.has(cid);
    const color=COLORS[cid%COLORS.length];
    const points=months.map((m,i)=>({
      x:lineX(i),
      y:chartY(monthDeltas[k][i]),
      count:monthDeltas[k][i]
    }));
    const line=d3.line().x(d=>d.x).y(d=>d.y).curve(d3.curveMonotoneX);
    const area=d3.area().x(d=>d.x).y0(chartBottom).y1(d=>d.y).curve(d3.curveMonotoneX);
    chartG.append("path").datum(points).attr("d",area)
      .attr("fill",color).attr("fill-opacity",muted?0.01:0.06);
    chartG.append("path").datum(points).attr("d",line)
      .attr("fill","none").attr("stroke",color)
      .attr("stroke-width",1.6).attr("stroke-opacity",muted?0.08:0.70)
      .style("filter","drop-shadow(0 0 4px "+color+")");
    // 末端节点
    const last=points[points.length-1];
    chartG.append("circle").attr("cx",last.x).attr("cy",last.y).attr("r",3.5)
      .attr("fill",color).attr("opacity",muted?0.08:0.9)
      .style("filter","drop-shadow(0 0 8px "+color+")");
  });

  // 基线 + 说明
  chartG.append("line").attr("x1",margin.left).attr("x2",W()-margin.right)
    .attr("y1",chartBottom).attr("y2",chartBottom)
    .attr("stroke","rgba(255,255,255,0.06)").attr("stroke-width",1);
  chartG.append("text").attr("x",W()/2).attr("y",chartBottom+28)
    .attr("text-anchor","middle").attr("fill","var(--text-muted)")
    .attr("font-size","10px").text("各分类月增量趋势");
}

// ══════════════════════════════════════════════════════════════
// COMMUNICATION
// ══════════════════════════════════════════════════════════════
window.addEventListener("message",e=>{
  if(e.data&&e.data.type==="mode"){
    switchMode(e.data.mode||"outliner",e.data.nodeId);
  }
  if(e.data&&e.data.type==="toggleCluster"){
    toggleCluster(e.data.cluster);
  }
});

// ── Init ───────────────────────────────────────────
const hash=window.location.hash.replace("#","");
const validModes=["outliner","focus","latest","timeline"];
const initMode=validModes.includes(hash)?hash:"outliner";
switchMode(initMode);

window.addEventListener("hashchange",()=>{
  const m=window.location.hash.replace("#","");
  if(validModes.includes(m))switchMode(m);
});
})();
</script></body></html>'''

    return (template
        .replace("__NODES__", nodes_json)
        .replace("__LINKS__", links_json)
        .replace("__CLUSTER_NAMES__", cluster_names_json)
        .replace("__COLORS__", colors_json)
        .replace("__WS_URL__", ws_url))
