"""
services/extractors/pdf.py
──────────────────────────
PDF 文件提取器，使用 pymupdf 提取正文文本。
依赖：pip install pymupdf
"""

from __future__ import annotations

from pathlib import Path

from .base import BaseExtractor

_MAX_CHARS = 2000


class PdfExtractor(BaseExtractor):

    def extract(self, path: str) -> str:
        try:
            import fitz  # pymupdf
        except ImportError:
            print("  [PdfExtractor] 缺少依赖：pip install pymupdf")
            return ""

        try:
            doc  = fitz.open(path)
            text = ""
            for page in doc:
                text += page.get_text()
                if len(text) >= _MAX_CHARS:
                    break
            doc.close()
            return text[:_MAX_CHARS].strip()
        except Exception as e:
            print(f"  [PdfExtractor] 读取失败 {Path(path).name}: {e}")
            return ""