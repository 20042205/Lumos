# LUMOS Sorting Agent

LUMOS 系统的核心归档引擎，基于语义聚类的本地文件自动分类工具。

输入本地文件目录，输出交互式知识图谱。

---

## 技术栈

| 模块 | 技术 |
|------|------|
| 语义向量 | bge-m3 (BAAI/bge-m3) |
| 降维 | UMAP (10D 聚类 + 2D 可视化) |
| 聚类 | HDBSCAN |
| 摘要生成 | Ollama / qwen2.5:7b（本地） |
| 可视化 | Plotly |
| 运行时 | Python 3.11 |

---

## 目录结构
```
lumos_sorting/
├── services/
│   ├── indexer.py       # 扫描文件，调用 LLM 生成 name/summary，写入 JSON
│   ├── embedder.py      # bge-m3 向量化，embedding 持久化
│   ├── clusterer.py     # UMAP 10D → HDBSCAN 聚类
│   ├── namer.py         # 从 summary 提取簇关键词，生成簇名
│   ├── visualizer.py    # UMAP 2D → Plotly 图谱渲染
│   ├── extractor.py     # 文件内容提取（当前支持 .txt）
│   └── pipeline.py      # 串联所有模块的统一入口
├── data/
│   └── index/
│       ├── file_index.json   # LLM 生成的文件索引（path/name/summary）
│       └── embeddings.npy    # 持久化的 embedding 矩阵
├── tests/
│   ├── test_extractor.py
│   └── test_files/
│       └── note/             # 测试用 .txt 文件
├── scripts/
│   └── run_demo.py           # 命令行入口
└── requirements.txt
```

---

## 环境配置


### 0. 进入workspace

```bash
cd ~/workspace/LUMOS
```

### 1. 安装 Conda

尚未安装 Conda 的话，推荐安装 Miniconda（轻量版）：
```bash
# macOS Apple Silicon
curl -O https://repo.anaconda.com/miniconda/Miniconda3-latest-MacOSX-arm64.sh
bash Miniconda3-latest-MacOSX-arm64.sh

# macOS Intel
curl -O https://repo.anaconda.com/miniconda/Miniconda3-latest-MacOSX-x86_64.sh
bash Miniconda3-latest-MacOSX-x86_64.sh
```

安装完成后重启终端，确认安装成功：
```bash
conda --version
```

### 2. 创建虚拟环境
```bash
conda create -n lumos python=3.11 -y
```

### 3. 激活环境
```bash
conda activate lumos
```

> 之后所有命令都在 `lumos` 环境下执行。终端前缀变为 `(lumos)` 表示激活成功。

### 4. 安装 Python 依赖
```bash
pip install -r requirements.txt
```

如果 `hdbscan` 安装报错（Mac 上需要编译 Cython），先执行：
```bash
xcode-select --install
pip install hdbscan --no-binary :all:
```

### 5. 安装并启动 Ollama

前往 [https://ollama.com](https://ollama.com) 下载 Mac 版安装包（`.dmg`），安装后：
```bash
# 拉取模型（约 4.7GB，只需执行一次）
ollama pull qwen2.5:7b

# 启动服务（保持此终端窗口开启，或后台运行）
ollama serve
```

确认服务正常：
```bash
curl http://localhost:11434/api/tags
```

返回 JSON 且包含 `qwen2.5:7b` 即为成功。

---

## 快速开始

### 进入项目目录
```bash
cd lumos_sorting
```

### 完整流程

扫描文件 → LLM 生成摘要 → 计算 embedding → 聚类 → 输出图谱
```bash
python scripts/run_demo.py
```

### 加载已有数据

跳过 LLM 和 embedding 计算，直接使用上次生成的结果
```bash
python scripts/run_demo.py --load_data
```

> `--load_data` 要求 `data/index/file_index.json` 和 `data/index/embeddings.npy` 已存在，否则直接报错退出。

### 参数说明

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `--load_data` | False | 跳过生成步骤，加载已有 index 和 embedding |
| `--granularity` | 3 | 聚类粒度，1=粗分 5=细分 |
| `--scan-dirs` | `tests/test_files/note` | 要扫描的文件目录，支持多个 |
| `--no-open` | False | 不自动在浏览器打开图谱 |

---

## data/index/file_index.json 结构
```json
[
  {
    "file_index": 0,
    "path": "/absolute/path/to/file.txt",
    "name": "LLM 生成的简短名称",
    "summary": "LLM 生成的详细摘要，显示在图谱 hover 浮窗中。"
  }
]
```

`file_index` 与 `embeddings.npy` 的行号严格对应，两者不可单独替换。

---

## 运行测试
```bash
pytest tests/test_extractor.py -v
```

---

## 当前进度

| 模块 | 状态 |
|------|------|
| .txt 文件读取 | ✅ |
| LLM 摘要生成（Ollama） | ✅ |
| JSON 解析双重防御 | ✅ |
| bge-m3 向量化 + 持久化 | ✅ |
| UMAP + HDBSCAN 聚类 | ✅ |
| Plotly 知识图谱 | ✅ |
| PDF / image / audio 提取 | 🔲 |
| FastAPI 后端接口 | 🔲 |
| hover 浮窗接入 summary | 🔲 |
| 用户测试 | 🔲 |

---

## 开发说明

**增量更新**：`build_index()` 默认增量模式，已处理的文件路径会跳过，只对新文件调用 LLM。强制重新生成传 `overwrite=True`。

**Embedding 持久化**：`embeddings.npy` 与 `file_index.json` 行号严格绑定。修改 `scan_dirs` 或文件列表后需删除两个文件重新生成，否则 `--load_data` 会因数量不一致报错退出。
```bash
rm data/index/file_index.json data/index/embeddings.npy
python scripts/run_demo.py
```

**聚类粒度调优**：粒度 3 是默认起点，文件类型单一时适当调高到 4~5，文件量大且类别明显时调低到 1~2。

**退出虚拟环境**：
```bash
conda deactivate
```
