"""
services/extractors/image.py
─────────────────────────────
图片文件提取器，通过 Ollama minicpm-v 生成图片描述。
依赖：Ollama 服务运行中，且已 pull minicpm-v 模型。
"""

from __future__ import annotations

import base64
import json
import urllib.request
from pathlib import Path

from .base import BaseExtractor

OLLAMA_BASE_URL  = "http://localhost:11434"
OLLAMA_MODEL     = "minicpm-v"
SUPPORTED_SUFFIX = {".png", ".jpg", ".jpeg", ".webp"}

_PROMPT = "请用1~2句中文描述这张图片的主要内容，保留关键信息和专业术语。"


class ImageExtractor(BaseExtractor):

    def extract(self, path: str) -> str:
        p = Path(path)
        if p.suffix.lower() not in SUPPORTED_SUFFIX:
            return ""

        # 读取图片并 base64 编码
        try:
            image_data = base64.b64encode(p.read_bytes()).decode("utf-8")
        except OSError as e:
            print(f"  [ImageExtractor] 读取图片失败 {p.name}: {e}")
            return ""

        # 调用 Ollama 多模态接口
        payload = json.dumps({
            "model":  OLLAMA_MODEL,
            "stream": False,
            "messages": [
                {
                    "role":    "user",
                    "content": _PROMPT,
                    "images":  [image_data],
                }
            ],
        }).encode("utf-8")

        req = urllib.request.Request(
            f"{OLLAMA_BASE_URL}/api/chat",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                result = json.loads(resp.read().decode())
                return result["message"]["content"].strip()
        except Exception as e:
            print(f"  [ImageExtractor] Ollama 调用失败 {p.name}: {e}")
            return ""