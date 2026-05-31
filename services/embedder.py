"""
services/embedder.py
────────────────────
职责：管理 bge-m3 模型生命周期，提供批量向量化、持久化接口。

持久化：
  save(path)  将 ndarray 保存为 .npy 文件
  load(path)  从 .npy 文件读取，文件不存在时抛出 FileNotFoundError
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

DEFAULT_MODEL_NAME  = "BAAI/bge-m3"


def _infer_embed_device() -> str:
    """优先 CUDA，其次 Apple MPS，否则 CPU。"""
    import torch
    if torch.cuda.is_available():
        return "cuda"
    mps = getattr(torch.backends, "mps", None)
    if mps is not None and mps.is_available():
        return "mps"
    return "cpu"
DEFAULT_BATCH_SIZE  = 32
DEFAULT_EMBED_PATH  = Path("data/index/embeddings.npy")


class Embedder:
    """
    bge-m3 模型单例封装。

    用法：
        embedder = Embedder()
        embedder = Embedder(eager=True)   # 立即加载（FastAPI lifespan 用）
        vecs = embedder.encode(texts)
        embedder.save(vecs)
        vecs = Embedder.load()
    """

    def __init__(
        self,
        model_name: str  = DEFAULT_MODEL_NAME,
        batch_size: int  = DEFAULT_BATCH_SIZE,
        eager:      bool = False,
    ) -> None:
        self.model_name = model_name
        self.batch_size = batch_size
        self._model: SentenceTransformer | None = None
        if eager:
            self._load_model()

    # ── 模型加载 ──────────────────────────────────────────────

    def _load_model(self) -> None:
        if self._model is None:
            from sentence_transformers import SentenceTransformer
            device = _infer_embed_device()
            print(f"  [Embedder] 加载模型 {self.model_name}  device={device} ...")
            self._model = SentenceTransformer(self.model_name, device=device)
            print("  [Embedder] 模型加载完成")

    @property
    def model(self) -> SentenceTransformer:
        self._load_model()
        return self._model  # type: ignore[return-value]

    def is_loaded(self) -> bool:
        return self._model is not None

    # ── 向量化 ────────────────────────────────────────────────

    def encode(
        self,
        texts:         list[str],
        show_progress: bool = True,
    ) -> np.ndarray:
        """
        批量将文本列表转换为语义向量。

        返回：
            np.ndarray  shape (len(texts), 1024)，float32，未归一化
        """
        if not texts:
            return np.empty((0, 1024), dtype=np.float32)

        return self.model.encode(
            texts,
            normalize_embeddings=False,
            show_progress_bar=show_progress,
            batch_size=self.batch_size,
        )

    # ── 持久化 ────────────────────────────────────────────────

    @staticmethod
    def save(
        embeddings: np.ndarray,
        path:       str | Path = DEFAULT_EMBED_PATH,
    ) -> None:
        """
        将 embedding 矩阵保存为 .npy 文件。
        自动创建父目录。
        """
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        np.save(str(path), embeddings)
        print(f"  [Embedder] embedding 已保存 → {path}  shape={embeddings.shape}")

    @staticmethod
    def load(path: str | Path = DEFAULT_EMBED_PATH) -> np.ndarray:
        """
        从 .npy 文件读取 embedding 矩阵。
        文件不存在时抛出 FileNotFoundError（由调用方处理 --load_data 逻辑）。
        """
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"embedding 文件不存在：{path}")
        embeddings = np.load(str(path))
        print(f"  [Embedder] embedding 已加载 ← {path}  shape={embeddings.shape}")
        return embeddings