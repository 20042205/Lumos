"""
services/extractors/txt.py
──────────────────────────
.txt / .md 文件提取器，直接读取文本内容。
"""

from __future__ import annotations

from pathlib import Path

from .base import BaseExtractor

_MAX_CHARS = 2000


class TxtExtractor(BaseExtractor):

    def extract(self, path: str) -> str:
        p = Path(path)
        for encoding in ("utf-8", "gbk"):
            try:
                return p.read_text(encoding=encoding)[:_MAX_CHARS]
            except (UnicodeDecodeError, OSError):
                continue
        return ""