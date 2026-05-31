# LUMOS

> 把本地文件丢进来，自动整理、聚类，生成一张可交互的"知识星图"。

LUMOS 是一套基于语义聚类的本地文件归档系统：扫描你的目录 → 大模型生成摘要 → 向量化 → 聚类 → 渲染交互式知识图谱。后端 Python + FastAPI，前端 React + D3，全部本地运行，零云依赖。

当前版本：**V3.0**

---

## 技术栈

| 模块 | 技术 |
|------|------|
| 语义向量 | bge-m3 (BAAI/bge-m3) |
| 降维 | UMAP（10D 聚类 + 2D 可视化） |
| 聚类 | HDBSCAN |
| 摘要生成 | Ollama / qwen2.5:7b（本地） |
| 图谱渲染 | D3.js（交互式，多视图） |
| 后端 | FastAPI + WebSocket |
| 前端 | React 19 + Vite + TailwindCSS + Zustand + Motion |
| 运行时 | Python 3.11 / Node 18+ |

---

## 目录结构
```
LUMOS_Complete/
├── main.py                       # 流水线统一入口（CLI）
├── backend/
│   └── main.py                   # FastAPI + WebSocket 服务
├── frontend/                     # React 前端（Vite）
│   └── src/screens/              # 主页 / 知识星图 / 文件库 / 设置 ...
├── services/
│   ├── indexer.py                # 扫描文件 + LLM 生成 name/summary
│   ├── embedder.py               # bge-m3 向量化，持久化 .npy
│   ├── clusterer.py              # UMAP 10D → HDBSCAN
│   ├── namer.py                  # 簇关键词 + 簇名
│   ├── visualizer_d3.py          # D3 交互式知识图谱渲染
│   ├── pipeline.py               # 串联所有模块
│   └── extractors/               # 多格式内容提取
│       ├── txt.py / pdf.py / image.py / audio.py / code.py / url.py
├── data/
│   ├── index/
│   │   ├── file_index.json       # 文件索引（path / name / summary）
│   │   ├── embeddings.npy        # 持久化的 embedding 矩阵
│   │   └── click_count.json      # 节点点击次数
│   └── graphs/                   # 生成的 HTML 图谱
├── tests/
│   ├── test_main.py
│   └── test_files/               # 测试文件
├── scripts/run_demo.py           # 旧版命令行入口（保留）
├── setup.sh                      # 一键环境初始化脚本
├── requirements.txt
└── 使用指南.md                    # 面向最终用户的图文指南
```

---

## 环境配置

### 0. 进入项目目录
```bash
cd "/Volumes/Disk/FUCKOFF!/other guys/板板/lumos/LUMOS_Complete"
```

### 1. 安装 Conda（已安装可跳过）

推荐 Miniconda（轻量版）：
```bash
# macOS Apple Silicon
curl -O https://repo.anaconda.com/miniconda/Miniconda3-latest-MacOSX-arm64.sh
bash Miniconda3-latest-MacOSX-arm64.sh

# macOS Intel
curl -O https://repo.anaconda.com/miniconda/Miniconda3-latest-MacOSX-x86_64.sh
bash Miniconda3-latest-MacOSX-x86_64.sh
```

确认安装：
```bash
conda --version
```

### 2. 创建并激活虚拟环境
```bash
conda create -n lumos python=3.11 -y
conda activate lumos
```

> 之后所有 Python 命令都在 `lumos` 环境下执行。

### 3. 安装 Python 依赖
```bash
pip install -r requirements.txt
```

如果 `hdbscan` 安装报错（Mac 上需要编译 Cython）：
```bash
xcode-select --install
pip install hdbscan --no-binary :all:
```

### 4. 安装并启动 Ollama

前往 [https://ollama.com](https://ollama.com) 下载 Mac 版安装包，安装后：
```bash
# 拉取模型（约 4.7GB，只需执行一次）
ollama pull qwen2.5:7b

# 启动服务
ollama serve
```

确认服务正常：
```bash
curl http://localhost:11434/api/tags
```
返回的 JSON 包含 `qwen2.5:7b` 即为成功。

### 5. 安装前端依赖
```bash
cd frontend
npm install
cd ..
```

> 也可以执行 `bash setup.sh` 一键完成 1~5 步。

---

## 快速开始

### 方式 A：完整界面（后端 + 前端）

终端 1 — 启动后端：
```bash
uvicorn backend.main:app --host 127.0.0.1 --port 8000
```
看到 `Application startup complete.` 即为成功。

终端 2 — 启动前端：
```bash
cd frontend
npm run dev
```
浏览器打开 `http://localhost:5173/`，进入"知识星图"即可看到图谱。

> 详细使用步骤参见 [`使用指南.md`](./使用指南.md)。

### 方式 B：单文件 HTML 图谱（无需前端）

```bash
# 完整流程：扫描 → LLM 摘要 → embedding → 聚类 → 输出图谱
python main.py

# 跳过 LLM 和 embedding，直接用上次生成的数据
python main.py --load-data

# 强制重新生成
python main.py --overwrite
```

生成的 HTML 在 `data/graphs/` 目录下，运行结束会自动在浏览器打开。

---

## CLI 参数

| 参数 | 默认 | 说明 |
|------|------|------|
| `--load-data` | False | 跳过生成步骤，加载已有 index 和 embedding |
| `--overwrite` | False | 强制重新生成 index 和 embedding |
| `--granularity` | 0.5 | 聚类粒度（0.0 粗分 ~ 1.0 细分） |
| `--scan-dirs` | `tests/test_files` | 要扫描的目录，支持多个 |
| `--output-dir` | `data/graphs` | 图谱 HTML 输出目录 |
| `--no-render` | False | 跳过图谱渲染（只跑聚类与命名） |
| `--no-open` | False | 不自动在浏览器打开图谱 |

### 整理你自己的目录
```bash
python main.py --scan-dirs "/Users/you/Documents/笔记" --overwrite
```
> 提示：把文件夹直接拖到终端窗口，路径会自动填进去。

---

## 前端界面（知识星图）

进入"知识星图"后可在四个 Tab 间切换：

| 视图 | 说明 |
|------|------|
| **大纲** | 中心是"知识库"，向外辐射出各个簇，整体俯瞰 |
| **聚焦** | 选定一个文件，看与之最相关的伙伴 |
| **最新** | 越亮越新，越暗紫色越旧 |
| **时间轴** | 按月份成团排列，下方有增长曲线 |

- 鼠标**滚轮**缩放，按住**拖动**整张图
- 点节点 → 跳到"聚焦"模式
- 左下角图例可隐藏 / 显示某个簇

---

## 数据文件结构

### `data/index/file_index.json`
```json
[
  {
    "file_index": 0,
    "path": "/absolute/path/to/file.txt",
    "name": "LLM 生成的简短名称",
    "summary": "LLM 生成的详细摘要，显示在 hover 浮窗中。"
  }
]
```

`file_index` 与 `embeddings.npy` 的行号严格对应，两者不可单独替换。修改扫描目录或文件列表后需删除两者重新生成：
```bash
rm data/index/file_index.json data/index/embeddings.npy
python main.py
```

---

## 支持的文件类型

| 类型 | 提取方式 |
|------|----------|
| `.txt` / `.md` | 直接读取 |
| `.pdf` | PyMuPDF |
| 图片（jpg/png/...） | OCR / 视觉模型 |
| 音频（mp3/wav/...） | faster-whisper |
| 代码（py/js/ts/...） | 源码解析 |
| URL（`urls.txt`） | trafilatura 抓取正文 |

把 URL 写进扫描目录里的 `urls.txt`（每行一个），流水线会自动抓取并纳入图谱。

---

## 运行测试
```bash
pytest tests/ -v
```

---

## 常见问题

**端口被占用 / port already in use**
```bash
lsof -ti:8000 | xargs kill -9     # 后端
lsof -ti:5173 | xargs kill -9     # 前端
```

**`npm run dev` 报错说 vite 找不到** — 在 `frontend/` 下执行 `npm install`。

**网页空白 / 没节点** — 先在项目根目录跑一次 `python main.py --overwrite` 生成数据。

**画面被黑幕盖住** — 浏览器强制刷新 `Cmd + Shift + R`。

更多面向最终用户的说明见 [`使用指南.md`](./使用指南.md)。

---

## 开发说明

**增量更新**：`indexer.build_index()` 默认增量模式，已处理的路径会跳过；强制重算传 `overwrite=True` 或在 CLI 加 `--overwrite`。

**Embedding 持久化**：`embeddings.npy` 与 `file_index.json` 行号严格绑定。修改 `scan_dirs` 或文件列表后必须同时删除两者，否则 `--load-data` 会因数量不一致退出。

**聚类粒度调优**：默认 `0.5`。文件类型单一时调高到 `0.7~0.9`（更细），文件量大且类别明显时调低到 `0.2~0.4`（更粗）。

**退出虚拟环境**：
```bash
conda deactivate
```

---

## 当前进度

| 模块 | 状态 |
|------|------|
| 多格式提取（txt / pdf / image / audio / code / url） | ✅ |
| LLM 摘要生成（Ollama） | ✅ |
| bge-m3 向量化 + 持久化 | ✅ |
| UMAP + HDBSCAN 聚类 | ✅ |
| D3 交互式知识图谱（大纲 / 聚焦 / 最新 / 时间轴） | ✅ |
| FastAPI + WebSocket 后端 | ✅ |
| React 前端（多屏） | ✅ |
| 点击计数持久化与多客户端同步 | ✅ |
| 增量更新流水线 | ✅ |
