"""
scripts/run_demo.py
───────────────────
LUMOS Sorting Agent 入口。

用法：
    python scripts/run_demo.py                        # 自动判断：有数据加载，没有则生成
    python scripts/run_demo.py --overwrite            # 强制重新生成
    python scripts/run_demo.py --granularity 4        # 调整聚类粒度
    python scripts/run_demo.py --no-open              # 不自动打开浏览器
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from services.pipeline import run_pipeline

DEFAULT_SCAN_DIRS = [
    "tests/test_files/",
]


def main() -> None:
    parser = argparse.ArgumentParser(description="LUMOS Sorting Agent")
    parser.add_argument(
        "--overwrite",
        action="store_true",
        default=False,
        help="强制重新生成 index 和 embedding，忽略已有数据",
    )
    parser.add_argument(
        "--load-data",
        action="store_true",
        default=False,
        help="强制使用已有数据，跳过 LLM 和 embedding 生成",
    )
    parser.add_argument(
    "--granularity",
    type=float,
    default=0.5,
    help="聚类颗粒度 0.0=粗分 1.0=细分（默认 0.5）",
    )
    parser.add_argument(
        "--no-open",
        action="store_true",
        help="不自动在浏览器打开图谱",
    )
    parser.add_argument(
        "--scan-dirs",
        nargs="+",
        default=DEFAULT_SCAN_DIRS,
        help="要扫描的文件目录（默认 tests/test_files）",
    )
    args = parser.parse_args()

    run_pipeline(
        scan_dirs=args.scan_dirs,
        granularity=args.granularity,
        overwrite=args.overwrite,
        load_data=args.load_data,
        auto_open=not args.no_open,
    )


if __name__ == "__main__":
    main()