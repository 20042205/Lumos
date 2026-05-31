"""
sample.py
LUMOS 聚类参数实验脚本。
用于测试不同颗粒度下的簇数量变化，辅助调参。
"""

# 颗粒度控制参数（1=粗分，5=细分）
GRANULARITY = 3

# HDBSCAN 颗粒度映射表
GRANULARITY_MAP = {1: 6, 2: 4, 3: 3, 4: 2, 5: 2}


def evaluate(embeddings, granularity=3):
    # 执行聚类并返回结果
    min_cluster_size = GRANULARITY_MAP[granularity]
    return min_cluster_size
