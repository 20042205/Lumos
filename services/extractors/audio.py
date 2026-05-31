"""
services/extractors/audio.py
─────────────────────────────
音频文件提取器，使用 faster-whisper 进行语音转写。
依赖：pip install faster-whisper
模型：base（轻量快速），可改为 large-v3 提升精度。
"""

from __future__ import annotations

import json
from pathlib import Path

from .base import BaseExtractor


def _get_model_size() -> str:
    """从配置文件读取 whisper 模型版本，默认 base。"""
    config_path = Path("data/config/settings.json")
    if config_path.exists():
        try:
            cfg = json.loads(config_path.read_text(encoding="utf-8"))
            return cfg.get("whisper_model", "base")
        except Exception:
            pass
    return "base"


_MODEL_SIZE = _get_model_size()  # 可选：tiny / base / small / medium / large-v3
_MAX_CHARS  = 2000


class AudioExtractor(BaseExtractor):

    def __init__(self) -> None:
        self._model = None

    def _load_model(self):
        """懒加载，首次调用时初始化模型。"""
        if self._model is None:
            try:
                from faster_whisper import WhisperModel
                self._model = WhisperModel(
                    _MODEL_SIZE,
                    device="cpu",        # Ubuntu 无 GPU 时用 cpu
                    compute_type="int8", # int8 量化，速度快内存低
                )
                print(f"  [AudioExtractor] 模型加载完成：whisper-{_MODEL_SIZE}")
            except ImportError:
                print("  [AudioExtractor] 缺少依赖：pip install faster-whisper")

    def extract(self, path: str) -> str:
        self._load_model()
        if self._model is None:
            return ""

        try:
            segments, _ = self._model.transcribe(
                path,
                language="zh",      # 中文优先，自动检测时改为 None
                beam_size=5,
            )
            text = " ".join(seg.text.strip() for seg in segments)
            return text[:_MAX_CHARS]
        except Exception as e:
            print(f"  [AudioExtractor] 转写失败 {Path(path).name}: {e}")
            return ""