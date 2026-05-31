"""
services/pipeline.py
────────────────────
职责：串联 indexer → embedder → clusterer → namer → visualizer，
      提供 run_pipeline() 作为唯一对外入口。

自动判断逻辑：
  - index JSON 和 embedding .npy 都存在 → 自动加载，跳过生成
  - 任一不存在 → 自动全量生成
  - overwrite=True → 强制重新生成，忽略已有数据

数据一致性校验：
  - index 条数与 embedding 行数不一致 → 自动回退到重新生成
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

import numpy as np

from .clusterer import ClusterResult, cluster, reduce_for_viz
from .embedder import Embedder
from .indexer import build_index, load_index
from .namer import name_clusters
from .visualizer_d3 import visualize_from_coords

DEFAULT_INDEX_PATH = Path("data/index/file_index.json")
DEFAULT_EMBED_PATH = Path("data/index/embeddings.npy")


# ══════════════════════════════════════════════════════════════
# 结果数据类
# ══════════════════════════════════════════════════════════════

@dataclass
class PipelineResult:
    """pipeline 全流程产物。"""
    index:          list[dict]
    embeddings:     np.ndarray         # shape (n, 1024)
    coords_2d:      np.ndarray         # shape (n, 2)
    cluster_result: ClusterResult
    cluster_names:  dict[int, str]
    graph_path:     Path | None = None
    created_at:     str = field(
        default_factory=lambda: datetime.now().strftime("%Y%m%d_%H%M%S")
    )

    @property
    def labels(self) -> np.ndarray:
        return self.cluster_result.labels

    @property
    def n_clusters(self) -> int:
        return self.cluster_result.n_clusters

    @property
    def n_noise(self) -> int:
        return self.cluster_result.n_noise

    def summary(self) -> str:
        return (
            f"文件数={len(self.index)}  "
            f"簇数={self.n_clusters}  "
            f"孤立点={self.n_noise}  "
            f"颗粒度={self.cluster_result.granularity}"
        )


# ══════════════════════════════════════════════════════════════
# 工具函数
# ══════════════════════════════════════════════════════════════

def _index_to_files(index: list[dict]) -> list[dict]:
    """
    将 index 记录转换为 visualizer 需要的 files 格式。
    name     → LLM 生成的简短名称（图谱节点标签）
    summary  → LLM 生成的摘要（hover 浮窗内容）
    modality → 根据文件后缀推断
    mtime    → 文件修改时间（ISO 格式字符串），用于时间轴/最新模式
    """
    import os
    from datetime import datetime, timedelta

    now = datetime.now()
    files: list[dict] = []
    for entry in index:
        path = entry["path"]
        # 尝试读取真实 mtime，不存在则使用合成时间戳
        if os.path.exists(path):
            ts = os.path.getmtime(path)
            mtime = datetime.fromtimestamp(ts).isoformat()
        else:
            # 将 file_index 映射到最近 180 天的随机时间点
            days_ago = (entry["file_index"] * 3 + hash(path) % 30) % 180
            mtime = (now - timedelta(days=days_ago)).isoformat()

        files.append({
            "name":     entry["name"],
            "summary":  entry["summary"],
            "modality": _infer_modality(path),
            "source":   path,
            "mtime":    mtime,
        })
    return files


def _infer_modality(path: str) -> str:
    """根据路径推断 modality（URL 无前缀后缀，需单独识别）。"""
    p = path.strip()
    if p.lower().startswith(("http://", "https://")):
        return "url"
    suffix = Path(p).suffix.lower()
    return {
        ".txt":  "note",
        ".md":   "md",
        ".pdf":  "pdf",
        ".ino":  "code",
        ".py":   "code",
        ".png":  "image",
        ".jpg":  "image",
        ".jpeg": "image",
        ".mp3":  "audio",
        ".m4a":  "audio",
        ".wav":  "audio",
    }.get(suffix, "note")


# ══════════════════════════════════════════════════════════════
# 主入口
# ══════════════════════════════════════════════════════════════

def run_pipeline(
    scan_dirs:   list[str | Path],
    urls:        list[str] | None = None,
    granularity: int = 3,
    overwrite:   bool = False,
    load_data:   bool = False,
    embedder:    Embedder | None = None,
    index_path:  str | Path = DEFAULT_INDEX_PATH,
    embed_path:  str | Path = DEFAULT_EMBED_PATH,
    output_dir:  str | Path = "data/graphs",
    render:      bool = True,
    auto_open:   bool = True,
    ws_url:      str  = "ws://127.0.0.1:8000/ws",
) -> PipelineResult:
    """
    完整聚类管道。

    参数：
        scan_dirs    要扫描的文件目录列表
        urls         额外 URL 列表（来自 urls.txt 或外部传入）
        granularity  1~5，聚类粒度，默认 3
        overwrite    True = 强制重新生成，忽略已有数据
        embedder     Embedder 实例；None 时自动创建
        index_path   index JSON 路径
        embed_path   embedding .npy 路径
        output_dir   图谱输出目录
        render       是否生成 Plotly HTML
        auto_open    是否自动打开浏览器
        ws_url       图谱页面点击同步 WebSocket 地址
    """
    index_path = Path(index_path)
    embed_path = Path(embed_path)
    urls = urls or []

    # ── 判断加载还是生成 ──────────────────────────────────────
    data_exists = index_path.exists() and embed_path.exists()

    if load_data:
        if not data_exists:
            raise FileNotFoundError(
                f"--load-data 要求 index 和 embedding 均存在，"
                f"但未找到：\n  {index_path}\n  {embed_path}"
            )
    elif overwrite:
        load_data = False
    else:
        load_data = data_exists  # 自动检测

    print(f"\n🔆 LUMOS Sorting Agent  "
          f"颗粒度={granularity}  "
          f"{'加载已有数据' if load_data else '重新生成'}")
    print("─" * 52)

    # ── 加载模式 ──────────────────────────────────────────────
    if load_data:
        print("[加载] 读取已有 index 和 embedding...")
        index      = load_index(index_path)
        embeddings = Embedder.load(embed_path)
        print(f"  index  → {len(index)} 条")
        print(f"  embedding → shape {embeddings.shape}")

        # 一致性校验：条数不匹配时报错退出
        if len(index) != len(embeddings):
            raise ValueError(
                f"index 条数（{len(index)}）与 embedding 行数"
                f"（{len(embeddings)}）不一致，请删除数据文件后重新生成"
            )

    # ── 生成模式 ──────────────────────────────────────────────
    if not load_data:
        print("[1/3] 扫描文件，LLM 生成 name/summary...")
        index = build_index(
            scan_dirs=scan_dirs,
            urls=urls,
            index_path=index_path,
            overwrite=overwrite,
        )

        print("[2/3] 生成 embedding...")
        if embedder is None:
            embedder = Embedder()

        # 以 summary 作为 embedding 输入（LLM 已提炼语义）
        # summary 为空时回退到 name
        summaries  = [
            entry["summary"] if entry["summary"] else entry["name"]
            for entry in index
        ]
        embeddings = embedder.encode(summaries)
        Embedder.save(embeddings, embed_path)

    # ── 聚类（加载和生成模式共用）────────────────────────────
    print("[聚类] UMAP 10D → HDBSCAN...")
    cluster_result = cluster(embeddings, granularity=granularity)

    print("[降维] UMAP 2D（可视化用）...")
    coords_2d = reduce_for_viz(embeddings)

    # ── 命名 ──────────────────────────────────────────────────
    print("[命名] 提取簇关键词...")
    files_for_namer = [
        {"text": e["summary"], "name": e["name"]}
        for e in index
    ]
    names = name_clusters(files_for_namer, cluster_result.labels)

    # ── 可视化 ────────────────────────────────────────────────
    graph_path: Path | None = None
    if render:
        print("[可视化] 渲染图谱...")
        ts         = datetime.now().strftime("%Y%m%d_%H%M%S")
        out        = Path(output_dir) / f"lumos_graph_{ts}.html"
        graph_path = visualize_from_coords(
            files=_index_to_files(index),
            coords_2d=coords_2d,
            result=cluster_result,
            cluster_names=names,
            output_path=out,
            auto_open=auto_open,
            ws_url=ws_url,
        )

    # ── 汇总 ──────────────────────────────────────────────────
    result = PipelineResult(
        index=index,
        embeddings=embeddings,
        coords_2d=coords_2d,
        cluster_result=cluster_result,
        cluster_names=names,
        graph_path=graph_path,
    )

    print(f"\n✅  {result.summary()}")
    if graph_path:
        print(f"   图谱 → {graph_path}")

    return result