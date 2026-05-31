"""
services/clusterer.py
─────────────────────
职责：将高维 embedding 降维并聚类，返回每个文件的簇标签。

两阶段流程：
  1. UMAP 10D：消除维度诅咒，让 HDBSCAN 能看到真实密度结构
  2. HDBSCAN：在 10D 空间做密度聚类，无需预设簇数

颗粒度控制：
  granularity 取值 0.0~1.0（连续值）
  0.0 = 最粗（min_cluster_size=15，只保留大类别）
  1.0 = 最细（min_cluster_size=2，2个文件即可成簇）
  线性映射，用户可精细控制分类粗细
"""

from __future__ import annotations

from dataclasses import dataclass

import hdbscan
import numpy as np
import umap

# ── 颗粒度映射范围 ────────────────────────────────────────────
GRANULARITY_MIN_CLUSTER_SIZE_MAX = 15   # granularity=0.0 时
GRANULARITY_MIN_CLUSTER_SIZE_MIN = 2    # granularity=1.0 时

# ── UMAP 参数 ─────────────────────────────────────────────────
UMAP_CLUSTER_PARAMS = dict(
    n_components=10,
    n_neighbors=10,
    min_dist=0.0,
    metric="cosine",
    random_state=42,
)

UMAP_VIZ_PARAMS = dict(
    n_components=2,
    n_neighbors=15,
    min_dist=0.4,
    spread=1.5,
    metric="cosine",
    random_state=42,
)


# ══════════════════════════════════════════════════════════════
# 数据类
# ══════════════════════════════════════════════════════════════

@dataclass
class ClusterResult:
    """聚类结果数据类，供下游 visualizer / namer 使用。"""
    labels:         np.ndarray   # shape (n,) int，-1 表示孤立点
    embeddings_10d: np.ndarray   # shape (n, 10)，聚类用降维结果
    n_clusters:     int          # 有效簇数（不含孤立点）
    n_noise:        int          # 孤立点数量
    granularity:    float        # 本次使用的颗粒度（0.0~1.0）


# ══════════════════════════════════════════════════════════════
# 颗粒度映射
# ══════════════════════════════════════════════════════════════

def _granularity_to_min_cluster_size(granularity: float) -> int:
    """
    将 0~1 的连续颗粒度值线性映射到 HDBSCAN min_cluster_size。

    granularity=0.0 → min_cluster_size=15（极粗）
    granularity=0.5 → min_cluster_size=8 （中等）
    granularity=1.0 → min_cluster_size=2 （极细）
    """
    granularity = max(0.0, min(1.0, granularity))
    mcs = GRANULARITY_MIN_CLUSTER_SIZE_MAX - granularity * (
        GRANULARITY_MIN_CLUSTER_SIZE_MAX - GRANULARITY_MIN_CLUSTER_SIZE_MIN
    )
    return max(2, round(mcs))


# ══════════════════════════════════════════════════════════════
# 降维函数
# ══════════════════════════════════════════════════════════════

def reduce_for_clustering(embeddings: np.ndarray) -> np.ndarray:
    """
    UMAP 降至 10 维，专用于聚类前的预处理。
    不可与可视化用的 2D 降维复用，参数不同。
    """
    print("  [Clusterer] UMAP 降维至 10 维（聚类专用）...")
    return umap.UMAP(**UMAP_CLUSTER_PARAMS).fit_transform(embeddings)


def reduce_for_viz(embeddings: np.ndarray) -> np.ndarray:
    """
    UMAP 降至 2D，仅用于 Plotly 可视化。
    在原始高维 embedding 上运行，不依赖 10D 中间结果。
    """
    print("  [Clusterer] UMAP 降维至 2D（可视化用）...")
    return umap.UMAP(**UMAP_VIZ_PARAMS).fit_transform(embeddings)


def _assign_noise_to_nearest_cluster(
    embeddings_10d: np.ndarray,
    labels: np.ndarray,
) -> np.ndarray:
    """
    将噪声点(-1)回填到最近簇中心，减少“未分类”节点。
    """
    if not np.any(labels == -1):
        return labels
    cluster_ids = sorted([int(c) for c in set(labels) if c != -1])
    if not cluster_ids:
        return labels

    centroids: dict[int, np.ndarray] = {}
    for cid in cluster_ids:
        idx = np.where(labels == cid)[0]
        if len(idx) > 0:
            centroids[cid] = embeddings_10d[idx].mean(axis=0)
    if not centroids:
        return labels

    new_labels = labels.copy()
    noise_idx = np.where(labels == -1)[0]
    for i in noise_idx:
        p = embeddings_10d[i]
        best_cid = min(
            centroids.keys(),
            key=lambda cid: float(np.linalg.norm(p - centroids[cid])),
        )
        new_labels[i] = best_cid
    return new_labels


# ══════════════════════════════════════════════════════════════
# 主入口
# ══════════════════════════════════════════════════════════════

def cluster(
    embeddings:  np.ndarray,
    granularity: float = 0.5,
) -> ClusterResult:
    """
    完整聚类流程：高维 embedding → UMAP 10D → HDBSCAN → ClusterResult。

    参数：
        embeddings   shape (n, D)，来自 embedder.encode()，未归一化
        granularity  0.0~1.0，聚类粒度，0=粗分，1=细分，默认 0.5

    返回：
        ClusterResult  包含 labels、中间降维结果和统计信息
    """
    if len(embeddings) == 0:
        raise ValueError("embeddings 不能为空")

    granularity      = max(0.0, min(1.0, float(granularity)))
    min_cluster_size = _granularity_to_min_cluster_size(granularity)

    # 阶段一：UMAP 10D
    embeddings_10d = reduce_for_clustering(embeddings)

    # 阶段二：HDBSCAN
    print(f"  [Clusterer] HDBSCAN 聚类（"
          f"颗粒度={granularity:.2f}，"
          f"min_cluster_size={min_cluster_size}）...")

    # 若首次结果全为噪声，自动降低 min_cluster_size 重试，提升鲁棒性
    tried_mcs: list[int] = []
    labels: np.ndarray | None = None
    n_clusters = 0
    n_noise = len(embeddings_10d)

    for mcs in range(min_cluster_size, 1, -1):
        if mcs in tried_mcs:
            continue
        tried_mcs.append(mcs)
        clusterer = hdbscan.HDBSCAN(
            min_cluster_size=mcs,
            min_samples=1,
            metric="euclidean",
            cluster_selection_method="eom",
        )
        labels = clusterer.fit_predict(embeddings_10d)
        n_clusters = int(len(set(labels)) - (1 if -1 in labels else 0))
        n_noise = int(np.sum(labels == -1))
        if n_clusters > 0 or mcs == 2:
            if n_clusters == 0 and mcs == 2:
                print("  [Clusterer] 提示：已回退到最细参数，仍全部为孤立点")
            elif mcs != min_cluster_size:
                print(f"  [Clusterer] 回退成功：min_cluster_size {min_cluster_size} → {mcs}")
            break

    assert labels is not None
    if n_clusters > 0 and n_noise > 0:
        labels = _assign_noise_to_nearest_cluster(embeddings_10d, labels)
        n_clusters = int(len(set(labels)) - (1 if -1 in labels else 0))
        n_noise = int(np.sum(labels == -1))
        print(f"  [Clusterer] 噪声回填后：{n_clusters} 个簇，{n_noise} 个孤立点")
    print(f"  [Clusterer] 完成：{n_clusters} 个簇，{n_noise} 个孤立点")

    return ClusterResult(
        labels=labels,
        embeddings_10d=embeddings_10d,
        n_clusters=n_clusters,
        n_noise=n_noise,
        granularity=granularity,
    )