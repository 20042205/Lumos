"""
services/namer.py
─────────────────
职责：为每个聚类簇生成可读的语义名称。

当前策略（关键词频次法）：
  从簇内所有文件的 text 字段提取中英文名词，
  过滤停用词后取频次最高的 2 个词拼接为簇名。
  不依赖 LLM，零额外延迟，答辩阶段够用。

升级路径（后期可替换 name_clusters 实现）：
  Option A  BERTopic c-TF-IDF：提取簇内代表性词组，质量更高
  Option B  LLM 命名：把簇内文件名+text 发给本地 LLM，生成自然语言类别名
            接口不变，只替换 _extract_keywords 实现即可
"""

from __future__ import annotations

import json
import re
import urllib.request
from collections import Counter

import numpy as np

# ── 停用词表 ──────────────────────────────────────────────────
# 中英文通用，过滤无语义的高频词
_STOPWORDS: frozenset[str] = frozenset({
    # 英文功能词
    "the", "and", "for", "with", "from", "that", "this", "are", "can",
    "not", "has", "its", "use", "used", "based", "using", "through",
    "into", "between", "such", "also", "more", "than", "which", "does",
    "have", "been", "will", "their", "they", "these", "those", "both",
    # 中文高频虚词
    "的", "了", "在", "是", "与", "和", "对", "将", "到", "中", "为",
    "以", "其", "但", "或", "如", "等", "于", "而", "被", "由", "向",
    # 太泛的领域词（在所有簇都高频，无区分度）
    "内容", "系统", "文件", "数据", "方法", "支持", "需要", "信息",
    "实现", "提供", "进行", "包括", "具有", "功能", "通过", "可以",
    "设计", "用户", "研究", "分析", "管理", "技术", "工具", "使用",
})

OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_MODEL = "qwen2.5:7b"
_NAME_SYSTEM_PROMPT = (
    "你是知识聚类命名助手。"
    "请根据给定簇内样本，生成一个简洁中文标题。"
    "仅输出标题，不要解释，不要标点装饰。"
)


def _extract_keywords(text: str) -> list[str]:
    """
    从单条文本中提取候选关键词。
    中文：提取 2~4 字词段；英文：提取 4 字以上单词（小写）。
    """
    zh = re.findall(r'[\u4e00-\u9fff]{2,4}', text)
    en = re.findall(r'[a-zA-Z]{4,}', text.lower())
    return [w for w in zh + en if w not in _STOPWORDS]


def _call_ollama(prompt: str) -> str:
    payload = json.dumps(
        {
            "model": OLLAMA_MODEL,
            "stream": False,
            "messages": [
                {"role": "system", "content": _NAME_SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        f"{OLLAMA_BASE_URL}/api/chat",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return str(data["message"]["content"]).strip()


def _llm_cluster_name(samples: list[str]) -> str | None:
    if not samples:
        return None
    prompt = (
        "下面是同一语义簇的样本，请为该簇生成 4-10 字中文标题。\n"
        "要求：准确、概括、可读，避免空泛词。\n\n"
        + "\n".join(f"- {s[:120]}" for s in samples[:8])
    )
    try:
        name = _call_ollama(prompt)
        name = re.sub(r"[\\r\\n`\"'。；;：:]+", "", name).strip()
        if 2 <= len(name) <= 20:
            return name
    except Exception:
        return None
    return None


def name_clusters(
    files:  list[dict],
    labels: np.ndarray,
    top_k:  int = 2,
) -> dict[int, str]:
    """
    为每个簇生成语义名称。

    参数：
        files   FILE 列表，每条包含 text 字段
        labels  shape (n,) int，来自 ClusterResult.labels
        top_k   取频次最高的几个词拼接为名称，默认 2

    返回：
        dict[label_int → cluster_name_str]
        -1 → "孤立点（未分类）"
    """
    cluster_names: dict[int, str] = {}

    for label in sorted(set(labels)):
        label = int(label)

        if label == -1:
            cluster_names[-1] = "孤立点（未分类）"
            continue

        # 收集该簇所有文件的关键词
        idxs  = [i for i, l in enumerate(labels) if int(l) == label]
        words: list[str] = []
        samples: list[str] = []
        for i in idxs:
            text = files[i].get("text", "")
            name = files[i].get("name", "")
            if text:
                words.extend(_extract_keywords(text))
            samples.append(f"{name}：{text}" if text else str(name))

        # 优先 LLM 命名（失败时回退关键词法）
        llm_name = _llm_cluster_name(samples)
        if llm_name:
            cluster_names[label] = llm_name
            continue

        # 词频统计，取 top_k
        if words:
            top = Counter(words).most_common(top_k)
            cluster_names[label] = " · ".join(w for w, _ in top)
        else:
            cluster_names[label] = f"语义簇 {label + 1}"

    return cluster_names
