"""
lumos_sorting/main.py
─────────────────────
项目根目录入口：在 lumos_sorting 下执行

    python main.py                          # 自动判断：有数据加载，没有则生成
    python main.py --overwrite              # 强制重新生成
    python main.py --granularity 4          # 调整聚类粒度
    python main.py --no-open                # 不自动打开浏览器
    python main.py --scan-dirs path1 path2  # 指定扫描目录
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent

DEFAULT_SCAN_DIRS = [
    str(_ROOT / "tests" / "test_files"),
]


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="LUMOS Sorting Agent：文件扫描 → LLM摘要 → 向量化 → 聚类 → 图谱",
    )
    p.add_argument(
        "--overwrite",
        action="store_true",
        default=False,
        help="强制重新生成 index 和 embedding",
    )
    p.add_argument(
        "--load-data",
        action="store_true",
        default=False,
        help="强制使用已有数据，跳过 LLM 和 embedding 生成",
    )
    p.add_argument(
        "--granularity",
        type=float,
        default=0.5,
        help="聚类颗粒度 0.0=粗分 1.0=细分（默认 0.5）",
    )
    p.add_argument(
        "--no-open",
        action="store_true",
        help="生成图谱后不自动在浏览器中打开",
    )
    p.add_argument(
        "--output-dir",
        type=Path,
        default=_ROOT / "data" / "graphs",
        help="图谱 HTML 输出目录（默认 data/graphs）",
    )
    p.add_argument(
        "--no-render",
        action="store_true",
        help="跳过 Plotly 图谱渲染（仅跑聚类与命名）",
    )
    p.add_argument(
        "--scan-dirs",
        nargs="+",
        default=DEFAULT_SCAN_DIRS,
        help="要扫描的文件目录，支持多个（默认 tests/test_files）",
    )
    return p


def _load_urls(scan_dirs: list[str]) -> list[str]:
    """从扫描目录里找 urls.txt，读取所有有效 URL。"""
    urls: list[str] = []
    for d in scan_dirs:
        url_file = Path(d) / "urls.txt"
        if not url_file.exists():
            continue
        for line in url_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("http") and re.match(r"^https?://", line):
                urls.append(line)
    return urls


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)

    if str(_ROOT) not in sys.path:
        sys.path.insert(0, str(_ROOT))

    from services import run_pipeline
    urls = _load_urls(args.scan_dirs)

    run_pipeline(
        scan_dirs=args.scan_dirs,
        urls=urls,
        granularity=args.granularity,
        overwrite=args.overwrite,
        load_data=args.load_data,
        output_dir=args.output_dir,
        render=not args.no_render,
        auto_open=not args.no_open,
        ws_url=args.ws_url if hasattr(args, "ws_url") else "ws://127.0.0.1:8000/ws",
    )


if __name__ == "__main__":
    main() 