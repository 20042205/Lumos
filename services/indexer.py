"""
services/indexer.py
───────────────────
职责：扫描文件目录，调用本地 LLM 为每个文件生成 name 和 summary，
      写入 data/index/file_index.json。

LLM 后端：Ollama 本地服务（默认 http://localhost:11434）
模型：qwen2.5:7b

JSON 结构（每条记录）：
  {
    "file_index": int,       # 全局递增索引，与 embeddings.npy 行号对应
    "path":       str,       # 文件绝对路径或 URL
    "name":       str,       # LLM 生成的简短名称（3~6字，图谱节点标签）
    "summary":    str        # LLM 生成的详细摘要（Plotly hover 浮窗内容）
  }

解析防御两层：
  第一层：system prompt 约束 LLM 只输出合法 JSON
  第二层：正则提取 {...} 块兜底
"""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.request
from pathlib import Path

from .extractors import REGISTRY, get_extractor
from .extractors.url import UrlExtractor

DEFAULT_INDEX_PATH = Path("data/index/file_index.json")

# 从 extractors 注册表自动读取，新增格式只需更新 REGISTRY
SUPPORTED_SUFFIXES = set(REGISTRY.keys())

_MAX_INPUT_CHARS = 1500

OLLAMA_BASE_URL = "http://localhost:11434"

def _get_ollama_model() -> str:
    """从配置文件读取 LLM 模型名，默认 qwen2.5:7b。"""
    config_path = Path("data/config/settings.json")
    if config_path.exists():
        try:
            cfg = json.loads(config_path.read_text(encoding="utf-8"))
            return cfg.get("ollama_model", "qwen2.5:7b")
        except Exception:
            pass
    return "qwen2.5:7b"

OLLAMA_MODEL = _get_ollama_model()

# ── 第一层防御：system prompt 严格约束输出格式 ─────────────────
_SYSTEM_PROMPT = (
    "你是一个文件摘要助手。"
    "只输出合法 JSON，不加任何解释、前缀、后缀或 markdown 代码块。"
)

_PROMPT = """\
根据以下文件内容生成两个字段：
1. name：3~6个字的简短中文名称，概括文件主题
2. summary：1~2句话的详细摘要，保留关键技术词汇，供鼠标悬停时展示

文件名：{filename}
文件内容：
{content}

输出格式（严格 JSON，不含其他任何内容）：
{{"name": "...", "summary": "..."}}
"""


# ── 工具函数 ──────────────────────────────────────────────────

def _is_url(item: str) -> bool:
    return item.startswith("http://") or item.startswith("https://")


def _extract_content(item: str | Path) -> str:
    """
    统一内容提取入口。
      - URL 字符串 → UrlExtractor
      - 本地文件路径 → 按后缀路由到对应 extractor
    提取失败返回空字符串。
    """
    try:
        if isinstance(item, str) and _is_url(item):
            return UrlExtractor().extract(item)[:_MAX_INPUT_CHARS]

        path = Path(item)
        return get_extractor(str(path)).extract(str(path))[:_MAX_INPUT_CHARS]

    except Exception as e:
        print(f"  [Indexer] 内容提取失败 {item}: {e}")
        return ""


def _parse_json_response(raw: str) -> dict | None:
    """
    两层 JSON 解析防御。

    第一层：直接 json.loads
    第二层：正则提取第一个 {...} 块再解析
    两层均失败返回 None。
    """
    # 第一层
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        pass

    # 第二层
    match = re.search(r'\{[^{}]+\}', raw, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except json.JSONDecodeError:
            pass

    return None


def _check_ollama() -> None:
    """
    检查 Ollama 服务是否运行，模型是否已拉取。
    任一不满足直接抛出异常。
    """
    try:
        req  = urllib.request.urlopen(f"{OLLAMA_BASE_URL}/api/tags", timeout=3)
        data = json.loads(req.read().decode())
    except urllib.error.URLError:
        raise RuntimeError("Ollama 服务未启动，请先运行：ollama serve")

    available = [m["name"] for m in data.get("models", [])]
    if not any(OLLAMA_MODEL in m for m in available):
        raise RuntimeError(
            f"模型 {OLLAMA_MODEL} 未找到。\n"
            f"已有模型：{available}\n"
            f"拉取命令：ollama pull {OLLAMA_MODEL}"
        )


def _call_ollama(prompt: str) -> str:
    """
    调用 Ollama /api/chat 接口，返回模型原始文本输出。
    """
    payload = json.dumps({
        "model":  OLLAMA_MODEL,
        "stream": False,
        "messages": [
            {"role": "system", "content": _SYSTEM_PROMPT},
            {"role": "user",   "content": prompt},
        ],
    }).encode("utf-8")

    req = urllib.request.Request(
        f"{OLLAMA_BASE_URL}/api/chat",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urllib.request.urlopen(req, timeout=60) as resp:
        result = json.loads(resp.read().decode())
        return result["message"]["content"].strip()


def _llm_name_and_summary(
    item:     str | Path,
    filename: str,
) -> tuple[str, str]:
    """
    为单个文件或 URL 调用 LLM 生成 name 和 summary。
    解析失败时 name 回退到 filename，summary 回退到空字符串。
    """
    content = _extract_content(item)
    if not content:
        return filename, ""

    prompt = _PROMPT.format(filename=filename, content=content)

    try:
        raw  = _call_ollama(prompt)
        data = _parse_json_response(raw)

        if data is None:
            print(
                f"  [Indexer] JSON 解析失败，回退文件名：{filename}\n"
                f"  原始输出：{raw[:120]}"
            )
            return filename, ""

        name    = str(data.get("name",    filename)).strip()
        summary = str(data.get("summary", "")).strip()
        return name, summary

    except Exception as e:
        print(f"  [Indexer] LLM 调用失败 {filename}: {e}")
        return filename, ""


# ── 主入口 ────────────────────────────────────────────────────

def build_index(
    scan_dirs:  list[str | Path],
    urls:       list[str] = [],
    index_path: str | Path = DEFAULT_INDEX_PATH,
    overwrite:  bool = False,
) -> list[dict]:
    """
    扫描目录 + URL 列表，为每项生成 name/summary，写入 index JSON。

    参数：
        scan_dirs   要扫描的本地目录列表
        urls        额外的 URL 列表（不经过目录扫描）
        index_path  输出 JSON 路径
        overwrite   True = 重新生成全部；False = 跳过已有记录（增量）

    返回：
        list[dict]  完整 index 列表
    """
    index_path = Path(index_path)
    index_path.parent.mkdir(parents=True, exist_ok=True)

    # 启动前检查 Ollama
    _check_ollama()
    print(f"  [Indexer] 使用模型：{OLLAMA_MODEL}")

    # 读取已有记录（增量模式）
    existing: dict[str, dict] = {}
    if not overwrite and index_path.exists():
        try:
            for entry in json.loads(index_path.read_text(encoding="utf-8")):
                existing[entry["path"]] = entry
            print(f"  [Indexer] 已有 {len(existing)} 条，增量更新")
        except (json.JSONDecodeError, KeyError):
            print("  [Indexer] index 文件损坏，重新生成")
            existing = {}

    # ── 收集本地文件 ──────────────────────────────────────────
    local_paths: list[Path] = []
    for d in scan_dirs:
        d = Path(d)
        if not d.exists():
            print(f"  [Indexer] 目录不存在，跳过：{d}")
            continue
        local_paths.extend(
            p for p in sorted(d.rglob("*"))   # rglob 递归扫描子目录
            if p.is_file() and p.suffix.lower() in SUPPORTED_SUFFIXES
        )

    # ── 合并本地文件 + URL ────────────────────────────────────
    # 统一格式：(path_or_url: str, display_name: str)
    all_items: list[tuple[str, str]] = (
        [(str(p.resolve()), p.name) for p in local_paths] +
        [(url, url) for url in urls]
    )

    if not all_items:
        raise ValueError(
            f"未找到任何可处理的文件或 URL。\n"
            f"支持的格式：{sorted(SUPPORTED_SUFFIXES)}"
        )

    print(f"  [Indexer] 共 {len(all_items)} 项（"
          f"本地文件 {len(local_paths)} + URL {len(urls)}）")

    # ── 逐项处理 ──────────────────────────────────────────────
    records: list[dict] = []
    for idx, (path_str, display_name) in enumerate(all_items):

        if path_str in existing and not overwrite:
            record = existing[path_str]
            record["file_index"] = idx
            print(f"  [Indexer] 跳过（已有）：{display_name}")
        else:
            print(f"  [Indexer] 生成 {idx + 1}/{len(all_items)}：{display_name}")
            name, summary = _llm_name_and_summary(path_str, display_name)
            record = {
                "file_index": idx,
                "path":       path_str,
                "name":       name,
                "summary":    summary,
            }

        records.append(record)

    # ── 写入 JSON ─────────────────────────────────────────────
    index_path.write_text(
        json.dumps(records, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"  [Indexer] 写入 {len(records)} 条 → {index_path}")
    return records


def load_index(index_path: str | Path = DEFAULT_INDEX_PATH) -> list[dict]:
    """
    读取已有 index JSON。
    文件不存在时抛出 FileNotFoundError，由 pipeline 的 load_data 分支处理。
    """
    index_path = Path(index_path)
    if not index_path.exists():
        raise FileNotFoundError(f"index 文件不存在：{index_path}")
    return json.loads(index_path.read_text(encoding="utf-8"))