"""
backend/main.py
───────────────
FastAPI + WebSocket 本地服务，支持多客户端同步。

启动：
    uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload

WebSocket 协议：
    客户端 → 服务端：
        { "type": "click", "path": "/abs/path/to/file.txt" }

    服务端 → 所有客户端：
        { "type": "init",      "clicks": { "path": count } }   连接时发送
        { "type": "click_ack", "path": "...", "click_count": 3, "ring_count": 0 }
"""

from __future__ import annotations

import asyncio
import json
import os
import threading
import subprocess
import sys
from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

app = FastAPI(title="LUMOS WebSocket API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

CLICK_COUNT_PATH = Path("data/index/click_count.json")
_file_lock       = threading.Lock()

GRAPHS_DIR = Path("data/graphs")

# ══════════════════════════════════════════════════════════════
# 连接管理器
# ══════════════════════════════════════════════════════════════

class ConnectionManager:
    """
    管理所有活跃的 WebSocket 连接。
    点击事件发生时广播给全部已连接客户端。
    """

    def __init__(self) -> None:
        self._connections: list[WebSocket] = []
        self._lock = asyncio.Lock()

    async def connect(self, ws: WebSocket) -> None:
        await ws.accept()
        async with self._lock:
            self._connections.append(ws)
        print(f"[WS] 客户端连接，当前连接数：{len(self._connections)}")

    async def disconnect(self, ws: WebSocket) -> None:
        async with self._lock:
            if ws in self._connections:
                self._connections.remove(ws)
        print(f"[WS] 客户端断开，当前连接数：{len(self._connections)}")

    async def broadcast(self, message: dict) -> None:
        """向所有客户端广播消息，发送失败的连接自动清理。"""
        dead: list[WebSocket] = []
        async with self._lock:
            targets = list(self._connections)

        for ws in targets:
            try:
                await ws.send_json(message)
            except Exception:
                dead.append(ws)

        # 清理失效连接
        if dead:
            async with self._lock:
                for ws in dead:
                    if ws in self._connections:
                        self._connections.remove(ws)
            print(f"[WS] 清理失效连接 {len(dead)} 个，"
                  f"当前连接数：{len(self._connections)}")

    async def send_to(self, ws: WebSocket, message: dict) -> None:
        """向单个客户端发送消息。"""
        try:
            await ws.send_json(message)
        except Exception as e:
            print(f"[WS] 单发失败：{e}")


manager = ConnectionManager()


# ══════════════════════════════════════════════════════════════
# 工具函数
# ══════════════════════════════════════════════════════════════

def _read_counts() -> dict[str, int]:
    if not CLICK_COUNT_PATH.exists():
        return {}
    try:
        return json.loads(CLICK_COUNT_PATH.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def _write_counts(counts: dict[str, int]) -> None:
    CLICK_COUNT_PATH.parent.mkdir(parents=True, exist_ok=True)
    CLICK_COUNT_PATH.write_text(
        json.dumps(counts, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def _ring_count(click_count: int) -> int:
    return min(5, click_count // 5)


# ══════════════════════════════════════════════════════════════
# 图谱界面相关接口
# ══════════════════════════════════════════════════════════════

FRONTEND_DIR = Path("frontend/dist")

@app.get("/", response_class=HTMLResponse)
def index():
    """返回 React 前端 SPA。"""
    spa = FRONTEND_DIR / "index.html"
    if spa.exists():
        return HTMLResponse(content=spa.read_text(encoding="utf-8"))
    # Fallback: show latest graph if frontend not built
    GRAPHS_DIR.mkdir(parents=True, exist_ok=True)
    graphs = sorted(GRAPHS_DIR.glob("lumos_graph_*.html"), key=lambda p: p.stat().st_mtime)
    if not graphs:
        return HTMLResponse(
            content="""<html><body style='background:#12100E;color:#F2EBE0;
                font-family:sans-serif;display:flex;align-items:center;
                justify-content:center;height:100vh;flex-direction:column;gap:16px'>
                <h2>LUMOS</h2><p>请先构建前端或运行 pipeline。</p></body></html>""",
            status_code=200,
        )
    return HTMLResponse(content=graphs[-1].read_text(encoding="utf-8"))

@app.get("/graphs", response_class=HTMLResponse)
def list_graphs():
    """列出所有历史图谱，点击可查看。"""
    GRAPHS_DIR.mkdir(parents=True, exist_ok=True)
    graphs = sorted(
        GRAPHS_DIR.glob("lumos_graph_*.html"),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    items = "".join([
        f'<li><a href="/graph/{p.name}" style="color:#7AB5CC">{p.name}</a></li>'
        for p in graphs
    ])
    return HTMLResponse(content=f"""
        <html><body style='background:#12100E;color:#F2EBE0;
            font-family:sans-serif;padding:40px'>
            <h2>LUMOS · 历史图谱</h2>
            <ul style='line-height:2'>{items or '<li>暂无图谱</li>'}</ul>
            <p><a href='/' style='color:#E8995A'>查看最新图谱</a></p>
        </body></html>
    """)

@app.get("/graph/{filename}")
def get_graph(filename: str):
    """返回指定图谱文件。"""
    path = GRAPHS_DIR / filename
    if not path.exists() or not filename.endswith(".html"):
        return HTMLResponse(content="图谱不存在", status_code=404)
    return HTMLResponse(content=path.read_text(encoding="utf-8"))


# ══════════════════════════════════════════════════════════════
# WebSocket/健康/点击等接口
# ══════════════════════════════════════════════════════════════

@app.get("/api/files")
def api_files():
    """返回文件索引 JSON。"""
    index_path = Path("data/index/file_index.json")
    if not index_path.exists():
        return []
    return json.loads(index_path.read_text(encoding="utf-8"))


@app.get("/api/graphs")
def api_graphs():
    """返回所有图谱文件名列表（按时间倒序）。"""
    GRAPHS_DIR.mkdir(parents=True, exist_ok=True)
    graphs = sorted(
        GRAPHS_DIR.glob("lumos_graph_*.html"),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    return [p.name for p in graphs]


@app.get("/api/stats")
def api_stats():
    """返回知识库统计：文件数、簇数、图谱版本数。"""
    import re

    index_path = Path("data/index/file_index.json")
    file_count = 0
    if index_path.exists():
        try:
            file_count = len(json.loads(index_path.read_text(encoding="utf-8")))
        except Exception:
            pass

    GRAPHS_DIR.mkdir(parents=True, exist_ok=True)
    graphs = sorted(GRAPHS_DIR.glob("lumos_graph_*.html"), key=lambda p: p.stat().st_mtime, reverse=True)
    graph_count = len(graphs)

    # 从最新图谱提取簇数
    cluster_count = 0
    if graphs:
        try:
            html = graphs[0].read_text(encoding="utf-8", errors="ignore")
            m = re.search(r'CLUSTER_NAMES\s*=\s*\{([^}]+)\}', html)
            if m:
                cluster_count = len(re.findall(r'"\d+":', m.group(0)))
        except Exception:
            pass

    return {
        "file_count":    file_count,
        "cluster_count": cluster_count,
        "graph_count":   graph_count,
    }


@app.get("/health")
def health():
    return {
        "status":      "ok",
        "connections": len(manager._connections),
    }

class OpenRequest(BaseModel):
    path: str

@app.post("/open")
def open_file(req: OpenRequest):
    """
    用系统默认应用打开本地文件。

    浏览器无法直接访问本地文件系统，由后端调用系统命令实现。
    """
    if req.path.startswith("http://") or req.path.startswith("https://"):
        return {"success": True, "url": req.path, "type": "url"}

    path = Path(req.path)

    if not path.exists():
        return {"success": False, "error": f"文件不存在：{req.path}"}

    try:
        if sys.platform == "darwin":
            subprocess.Popen(["open", str(path)])
        elif sys.platform.startswith("linux"):
            display = os.environ.get("DISPLAY", "")
            if not display:
                # 无图形界面，返回路径让前端展示提示
                return {
                    "success": False,
                    "error":   f"无图形界面，文件路径：{path}",
                    "path":    str(path),
                }
            env = {**os.environ, "DISPLAY": display}
            subprocess.Popen(["xdg-open", str(path)], env=env)
        elif sys.platform == "win32":
            subprocess.Popen(["start", str(path)], shell=True)
        else:
            return {"success": False, "error": f"不支持的平台：{sys.platform}"}

        return {"success": True, "path": str(path), "type": "file"}

    except Exception as e:
        return {"success": False, "error": str(e)}


@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await manager.connect(ws)

    # 连接时推送全量点击数，让新页面恢复已有光晕
    with _file_lock:
        counts = _read_counts()
    await manager.send_to(ws, {
        "type":   "init",
        "clicks": counts,
    })

    try:
        while True:
            data = await ws.receive_json()

            if data.get("type") != "click":
                continue

            path = data.get("path", "").strip()
            if not path:
                continue

            # 更新点击数（线程安全）
            with _file_lock:
                counts       = _read_counts()
                counts[path] = counts.get(path, 0) + 1
                _write_counts(counts)
                count = counts[path]

            print(f"[WS] 点击：{Path(path).name}  "
                  f"次数：{count}  "
                  f"光晕：{_ring_count(count)} 圈  "
                  f"广播至 {len(manager._connections)} 个客户端")

            # 广播给所有客户端（包括触发者）
            await manager.broadcast({
                "type":        "click_ack",
                "path":        path,
                "click_count": count,
                "ring_count":  _ring_count(count),
            })

    except WebSocketDisconnect:
        await manager.disconnect(ws)
    except Exception as e:
        print(f"[WS] 异常：{e}")
        await manager.disconnect(ws)

# ══════════════════════════════════════════════════════════════
# 前端静态资源（生产模式）
# 挂载在最后，避免覆盖 API 路由
# ══════════════════════════════════════════════════════════════
if FRONTEND_DIR.exists():
    app.mount("/assets", StaticFiles(directory=str(FRONTEND_DIR / "assets")), name="assets")
