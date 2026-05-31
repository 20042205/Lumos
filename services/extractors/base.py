"""
services/extractors/base.py
───────────────────────────
抽象基类，定义所有 extractor 的统一接口。
"""

from __future__ import annotations

from abc import ABC, abstractmethod


class BaseExtractor(ABC):

    @abstractmethod
    def extract(self, path: str) -> str:
        """
        从文件中提取用于 embedding 的文本。

        参数：
            path  文件绝对路径

        返回：
            str   提取的文本内容，失败时返回空字符串
        """
        raise NotImplementedError