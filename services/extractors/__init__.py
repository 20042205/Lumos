"""
services/extractors/__init__.py
────────────────────────────────
modality 路由注册表，根据文件后缀返回对应 extractor 实例。
新增格式只需：
  1. 在此目录新建 xxx.py 继承 BaseExtractor
  2. 在 REGISTRY 里加一行
"""

from __future__ import annotations

from pathlib import Path

from .audio import AudioExtractor
from .base import BaseExtractor
from .code import CodeExtractor
from .image import ImageExtractor
from .pdf import PdfExtractor
from .txt import TxtExtractor
from .url import UrlExtractor

# 后缀 → extractor 类映射
REGISTRY: dict[str, type[BaseExtractor]] = {
    # 文本
    ".txt":  TxtExtractor,
    ".md":   TxtExtractor,
    # PDF
    ".pdf":  PdfExtractor,
    # 图片
    ".png":  ImageExtractor,
    ".jpg":  ImageExtractor,
    ".jpeg": ImageExtractor,
    ".webp": ImageExtractor,
    # 音频
    ".mp3":  AudioExtractor,
    ".m4a":  AudioExtractor,
    ".wav":  AudioExtractor,
    # 代码
    ".py":   CodeExtractor,
    ".ino":  CodeExtractor,
    ".cpp":  CodeExtractor,
    ".c":    CodeExtractor,
    ".h":    CodeExtractor,
    ".js":   CodeExtractor,
    ".ts":   CodeExtractor,
}


def get_extractor(path: str) -> BaseExtractor:
    """
    根据文件后缀返回对应 extractor 实例。
    不支持的后缀抛出 ValueError。
    """
    suffix = Path(path).suffix.lower()
    cls = REGISTRY.get(suffix)
    if cls is None:
        raise ValueError(
            f"不支持的文件类型：{suffix}\n"
            f"当前支持：{sorted(REGISTRY.keys())}"
        )
    return cls()


def is_supported(path: str) -> bool:
    """检查文件是否在支持列表中。"""
    return Path(path).suffix.lower() in REGISTRY


__all__ = [
    "get_extractor",
    "is_supported",
    "REGISTRY",
    "BaseExtractor",
    "TxtExtractor",
    "PdfExtractor",
    "ImageExtractor",
    "AudioExtractor",
    "UrlExtractor",
    "CodeExtractor",
]