"""
services/extractors/code.py
───────────────────────────
代码文件提取器，提取文件名 + 所有注释行作为语义输入。
支持：.py .ino .cpp .c .h .js .ts
注释密度低时回退到文件名 + 前 30 行代码。
"""

from __future__ import annotations

import re
from pathlib import Path

from .base import BaseExtractor

_MAX_CHARS = 2000


class CodeExtractor(BaseExtractor):

    def extract(self, path: str) -> str:
        p = Path(path)

        # 读取文件
        raw = None
        for encoding in ("utf-8", "gbk"):
            try:
                raw = p.read_text(encoding=encoding)[:_MAX_CHARS * 2]
                break
            except (UnicodeDecodeError, OSError):
                continue

        if not raw:
            return ""

        lines    = raw.splitlines()
        header   = [f"文件：{p.name}"]
        comments = []
        in_block = False

        for line in lines:
            stripped = line.strip()

            # 块注释（/** ... */ 或 /* ... */）
            if "/**" in stripped or (stripped.startswith("/*") and "*/" not in stripped):
                in_block = True
            if in_block:
                clean = re.sub(r'^\s*\*+\s?', '', stripped)
                if clean and clean != "/":
                    comments.append(clean)
                if "*/" in stripped:
                    in_block = False
                continue

            # 单行注释：// 或 #
            if stripped.startswith("//") or stripped.startswith("#"):
                clean = re.sub(r'^[/#]+\s*', '', stripped).strip()
                if clean:
                    comments.append(clean)

        if comments:
            content = "\n".join(header + comments)
        else:
            # 注释稀少：回退到文件名 + 前 30 行
            content = "\n".join(header + lines[:30])

        return content[:_MAX_CHARS]