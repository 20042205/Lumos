"""
services/extractors/url.py
──────────────────────────
URL 内容提取器，使用 trafilatura 抓取网页正文。
依赖：pip install trafilatura
"""

from __future__ import annotations

from .base import BaseExtractor

_MAX_CHARS = 2000


class UrlExtractor(BaseExtractor):

    def extract(self, path: str) -> str:
        """
        参数 path 在 URL 场景下传入的是 URL 字符串。
        """
        try:
            import trafilatura
        except ImportError:
            print("  [UrlExtractor] 缺少依赖：pip install trafilatura")
            return ""

        try:
            downloaded = trafilatura.fetch_url(path)
            if not downloaded:
                print(f"  [UrlExtractor] 抓取失败：{path}")
                return ""

            text = trafilatura.extract(
                downloaded,
                include_comments=False,
                include_tables=True,
                no_fallback=False,
            )
            return (text or "")[:_MAX_CHARS]
        except Exception as e:
            print(f"  [UrlExtractor] 提取失败 {path}: {e}")
            return ""