#!/bin/bash
# ══════════════════════════════════════════════════════════════
# LUMOS Sorting Agent — 一键启动脚本（macOS）
# 用法：bash setup.sh
# ══════════════════════════════════════════════════════════════

set -e

# ── 颜色定义 ──────────────────────────────────────────────────
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
ORANGE='\033[0;33m'
NC='\033[0m'

info()    { echo -e "${BLUE}[LUMOS]${NC} $1"; }
success() { echo -e "${GREEN}[✓]${NC} $1"; }
warn()    { echo -e "${YELLOW}[!]${NC} $1"; }
error()   { echo -e "${RED}[✗]${NC} $1"; exit 1; }
ask()     { echo -e "${ORANGE}[?]${NC} $1"; }

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo ""
echo -e "${ORANGE}"
echo "  ██╗     ██╗   ██╗███╗   ███╗ ██████╗ ███████╗"
echo "  ██║     ██║   ██║████╗ ████║██╔═══██╗██╔════╝"
echo "  ██║     ██║   ██║██╔████╔██║██║   ██║███████╗"
echo "  ██║     ██║   ██║██║╚██╔╝██║██║   ██║╚════██║"
echo "  ███████╗╚██████╔╝██║ ╚═╝ ██║╚██████╔╝███████║"
echo "  ╚══════╝ ╚═════╝ ╚═╝     ╚═╝ ╚═════╝ ╚══════╝"
echo -e "${NC}"
echo -e "  ${BLUE}Sorting Agent — macOS 一键启动${NC}"
echo ""

# ══════════════════════════════════════════════════════════════
# 第一步：检查系统依赖
# ══════════════════════════════════════════════════════════════
echo -e "${BLUE}━━ 第一步：检查系统依赖 ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"

# 检查 conda
if ! command -v conda &>/dev/null; then
    warn "未检测到 conda，正在安装 Miniconda..."
    OS=$(uname -s)
    ARCH=$(uname -m)
    if [ "$OS" = "Darwin" ]; then
        if [ "$ARCH" = "arm64" ]; then
            MINICONDA_URL="https://repo.anaconda.com/miniconda/Miniconda3-latest-MacOSX-arm64.sh"
        else
            MINICONDA_URL="https://repo.anaconda.com/miniconda/Miniconda3-latest-MacOSX-x86_64.sh"
        fi
    else
        if [ "$ARCH" = "aarch64" ]; then
            MINICONDA_URL="https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-aarch64.sh"
        else
            MINICONDA_URL="https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh"
        fi
    fi
    curl -fsSL "$MINICONDA_URL" -o /tmp/miniconda.sh
    bash /tmp/miniconda.sh -b -p "$HOME/miniconda3"
    eval "$($HOME/miniconda3/bin/conda shell.bash hook)"
    success "Miniconda 安装完成"
else
    success "conda $(conda --version)"
fi

# 检查 Ollama
if ! command -v ollama &>/dev/null; then
    warn "未检测到 Ollama"
    ask "是否现在安装 Ollama？(y/n)"
    read -r install_ollama
    if [[ "$install_ollama" =~ ^[Yy]$ ]]; then
        info "请前往 https://ollama.com 下载安装，安装完成后重新运行此脚本"
        if [ "$(uname -s)" = "Darwin" ]; then
            open "https://ollama.com"
        else
            xdg-open "https://ollama.com" 2>/dev/null || \
            echo "  请手动打开：https://ollama.com"
        fi
        exit 0
    else
        warn "跳过 Ollama 安装，LLM 摘要生成功能将不可用"
    fi
else
    success "Ollama $(ollama --version 2>/dev/null | head -1)"
fi

echo ""

# ══════════════════════════════════════════════════════════════
# 第二步：创建/激活 conda 环境
# ══════════════════════════════════════════════════════════════
echo -e "${BLUE}━━ 第二步：Python 虚拟环境 ━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"

ENV_NAME="lumos"

if conda env list | grep -q "^$ENV_NAME "; then
    success "conda 环境 '$ENV_NAME' 已存在，跳过创建"
    eval "$(conda shell.bash hook)"
    conda activate "$ENV_NAME"
    success "已激活环境：$ENV_NAME"

    # 检查关键依赖是否已安装
    if python -c "import sentence_transformers, hdbscan, umap, fastapi" &>/dev/null; then
        success "依赖已安装，跳过第三步"
        SKIP_DEPS=true
    else
        warn "检测到依赖缺失，将重新安装"
        SKIP_DEPS=false
    fi
else
    info "创建 conda 环境 '$ENV_NAME'（Python 3.11）..."
    conda create -n "$ENV_NAME" python=3.11 -y
    eval "$(conda shell.bash hook)"
    conda activate "$ENV_NAME"
    success "环境创建完成，已激活"
    SKIP_DEPS=false
fi

echo ""

# ══════════════════════════════════════════════════════════════
# 第三步：安装 Python 依赖
# ══════════════════════════════════════════════════════════════
echo -e "${BLUE}━━ 第三步：安装 Python 依赖 ━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"

if [ "${SKIP_DEPS:-false}" = true ]; then
    success "依赖已存在，跳过安装"
else
    info "配置 pip 镜像源（交大）..."
    pip config set global.index-url https://pypi.sjtu.edu.cn/simple -q

    info "安装 umap-learn（conda-forge，避免编译问题）..."
    conda install -c conda-forge umap-learn -y -q
    success "umap-learn 安装完成"

    info "安装其余依赖..."
    pip install \
        sentence-transformers \
        hdbscan \
        plotly \
        "numpy<2.0" \
        scikit-learn \
        scipy \
        fastapi \
        "uvicorn[standard]" \
        websockets \
        pymupdf \
        pillow \
        trafilatura \
        faster-whisper \
        python-multipart \
        -q
    success "所有 Python 依赖安装完成"
fi

echo ""

# ══════════════════════════════════════════════════════════════
# 第四步：Ollama 模型
# ══════════════════════════════════════════════════════════════
echo -e "${BLUE}━━ 第四步：Ollama 模型 ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"

if command -v ollama &>/dev/null; then

    if ! ollama list &>/dev/null; then
        info "启动 Ollama 服务..."
        ollama serve &>/dev/null &
        sleep 3
    fi

    AVAILABLE_MODELS=$(ollama list 2>/dev/null | tail -n +2 | awk '{print $1}')

    # ── 文本摘要模型（qwen2.5）────────────────────────────────
    echo ""
    info "【文本摘要模型】用于生成文件 name 和 summary"

    if echo "$AVAILABLE_MODELS" | grep -q "qwen2.5"; then
        success "已有 qwen2.5 模型："
        echo "$AVAILABLE_MODELS" | grep "qwen2.5" | while read -r m; do
            echo "    · $m"
        done
    else
        warn "未检测到 qwen2.5 模型"
        echo ""
        echo "  推荐版本："
        echo "    1) qwen2.5:7b   （4.7GB，速度快，普通配置推荐）"
        echo "    2) qwen2.5:14b  （9GB，质量更好，M 系芯片推荐）"
        echo "    3) 跳过"
        echo ""
        ask "请选择 (1/2/3)："
        read -r qwen_choice
        case "$qwen_choice" in
            1)
                info "下载 qwen2.5:7b（约 4.7GB）..."
                ollama pull qwen2.5:7b
                success "qwen2.5:7b 下载完成"
                ;;
            2)
                info "下载 qwen2.5:14b（约 9GB）..."
                ollama pull qwen2.5:14b
                success "qwen2.5:14b 下载完成"
                ;;
            *)
                warn "跳过，文本摘要功能将不可用"
                ;;
        esac
    fi

    # ── 图片理解模型（minicpm-v）─────────────────────────────
    echo ""
    info "【图片理解模型】用于提取图片内容描述（minicpm-v）"

    if echo "$AVAILABLE_MODELS" | grep -q "minicpm-v"; then
        success "minicpm-v 已安装，跳过"
    else
        warn "未检测到 minicpm-v"
        echo ""
        echo "  minicpm-v 约 5.5GB，用于图片文件的语义提取"
        echo "  如果不需要处理图片文件可以跳过"
        echo ""
        ask "是否下载 minicpm-v？(y/n，默认 n)"
        read -r minicpm_choice
        if [[ "$minicpm_choice" =~ ^[Yy]$ ]]; then
            info "下载 minicpm-v（约 5.5GB）..."
            ollama pull minicpm-v
            success "minicpm-v 下载完成"
        else
            warn "跳过，图片文件将回退到文件名作为摘要"
        fi
    fi

    echo ""
    info "当前已安装模型："
    ollama list 2>/dev/null | tail -n +2 | while read -r line; do
        echo "    · $line"
    done

else
    warn "Ollama 未安装，跳过模型检查"
fi

# ── faster-whisper 模型预下载 ─────────────────────────────────
echo ""
info "【音频转写模型】faster-whisper（用于 .mp3/.m4a/.wav 文件）"

WHISPER_MODEL="base"

if [ "${SKIP_DEPS:-false}" = true ]; then
    # 读取已有配置
    if [ -f "data/config/settings.json" ]; then
        WHISPER_MODEL=$(python -c "
import json
cfg = json.load(open('data/config/settings.json'))
print(cfg.get('whisper_model', 'base'))
" 2>/dev/null || echo "base")
        success "已有 Whisper 配置：$WHISPER_MODEL，跳过下载"
    else
        warn "未找到 Whisper 配置，使用默认 base"
    fi
else
    echo ""
    echo "  可选版本："
    echo "    1) base     （150MB，速度快）"
    echo "    2) small    （500MB，推荐）"
    echo "    3) large-v3 （3GB，中文效果最好）"
    echo "    4) 跳过（运行时自动下载 base）"
    echo ""
    ask "请选择 (1/2/3/4，默认 4)："
    read -r whisper_choice

    case "$whisper_choice" in
        1) WHISPER_MODEL="base"     ;;
        2) WHISPER_MODEL="small"    ;;
        3) WHISPER_MODEL="large-v3" ;;
        *)
            warn "跳过，音频处理时自动下载 base 模型"
            WHISPER_MODEL="base"
            ;;
    esac

    if [[ "$whisper_choice" =~ ^[123]$ ]]; then
        info "预下载 faster-whisper $WHISPER_MODEL 模型..."
        python -c "
from faster_whisper import WhisperModel
print('  正在下载 $WHISPER_MODEL...')
WhisperModel('$WHISPER_MODEL', device='cpu', compute_type='int8')
print('  下载完成')
"
        success "faster-whisper $WHISPER_MODEL 预下载完成"
    fi

    mkdir -p data/config
    python -c "
import json, pathlib
cfg_path = pathlib.Path('data/config/settings.json')
cfg = json.loads(cfg_path.read_text()) if cfg_path.exists() else {}
cfg['whisper_model'] = '$WHISPER_MODEL'
cfg_path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2))
" 2>/dev/null || true
fi

echo ""

# ══════════════════════════════════════════════════════════════
# 第五步：运行参数配置
# ══════════════════════════════════════════════════════════════
echo -e "${BLUE}━━ 第五步：运行参数配置 ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

# ── 扫描目录 ──────────────────────────────────────────────────
echo -e "${BLUE}[1/5] 扫描目录${NC}"
echo "  默认：tests/test_files（递归扫描所有子目录）"
ask "是否使用自定义目录？(y/n，默认 n)"
read -r custom_dir
if [[ "$custom_dir" =~ ^[Yy]$ ]]; then
    ask "请输入目录路径（多个目录用空格分隔）："
    read -r scan_dirs
    if [ -z "$scan_dirs" ]; then
        warn "输入为空，使用默认目录"
        scan_dirs="tests/test_files"
    fi
else
    scan_dirs="tests/test_files"
fi
success "扫描目录：$scan_dirs"
echo ""

# ── 数据加载方式 ──────────────────────────────────────────────
echo -e "${BLUE}[2/5] 数据加载方式${NC}"

INDEX_EXISTS=false
EMBED_EXISTS=false
[ -f "data/index/file_index.json" ] && INDEX_EXISTS=true
[ -f "data/index/embeddings.npy"  ] && EMBED_EXISTS=true

if $INDEX_EXISTS && $EMBED_EXISTS; then
    INDEX_COUNT=$(python -c "
import json
print(len(json.load(open('data/index/file_index.json'))))
" 2>/dev/null || echo "?")
    if [ "$(uname -s)" = "Darwin" ]; then
        EMBED_TIME=$(stat -f "%Sm" -t "%Y-%m-%d %H:%M" \
            data/index/embeddings.npy 2>/dev/null || echo "未知")
    else
        EMBED_TIME=$(stat -c "%y" data/index/embeddings.npy \
            2>/dev/null | cut -d'.' -f1 || echo "未知")
    fi
    echo "  检测到已有数据："
    echo "    · file_index.json  （${INDEX_COUNT} 条记录）"
    echo "    · embeddings.npy   （生成时间：${EMBED_TIME}）"
    echo ""
    echo "  请选择加载方式："
    echo "    1) 自动判断（有数据则加载，新文件才调用 LLM）[默认]"
    echo "    2) 强制重新生成（重新调用 LLM + 重算 embedding）"
    echo "    3) 只重新聚类（保留 index 和 embedding，调整颗粒度用）"
    echo ""
    ask "请选择 (1/2/3，默认 1)："
    read -r load_choice
    case "${load_choice:-1}" in
        2)
            overwrite_flag="--overwrite"
            load_mode="强制重新生成"
            ;;
        3)
            overwrite_flag=""
            load_mode="只重新聚类（复用已有数据）"
            ;;
        *)
            overwrite_flag=""
            load_mode="自动判断（增量更新）"
            ;;
    esac
else
    warn "未检测到已有数据，将执行完整流程"
    echo "  流程：扫描文件 → LLM 生成摘要 → 计算 embedding → 聚类 → 生成图谱"
    overwrite_flag=""
    load_mode="完整生成"
fi
success "加载方式：$load_mode"
echo ""

# ── 聚类颗粒度 ────────────────────────────────────────────────
echo -e "${BLUE}[3/5] 聚类颗粒度${NC}"
echo "  控制分类的粗细程度："
echo "    0.0  极粗 — 少量大类别"
echo "    0.3  偏粗 — 3~5 个类别"
echo "    0.5  中等 — 平衡分类 [默认]"
echo "    0.7  偏细 — 更多小类别"
echo "    1.0  极细 — 尽可能细分"
echo ""
ask "请输入颗粒度 (0.0~1.0，直接回车使用 0.5)："
read -r granularity
granularity=${granularity:-0.5}

if ! echo "$granularity" | grep -qE '^[01](\.[0-9]+)?$|^0\.[0-9]+$'; then
    warn "格式不正确，使用默认值 0.5"
    granularity=0.5
elif (( $(echo "$granularity > 1.0" | bc -l) )) || \
     (( $(echo "$granularity < 0.0" | bc -l) )); then
    warn "超出范围，使用默认值 0.5"
    granularity=0.5
fi
success "聚类颗粒度：$granularity"
echo ""

# ── LLM 模型选择 ──────────────────────────────────────────────
echo -e "${BLUE}[4/5] LLM 摘要模型${NC}"
selected_model=""

if command -v ollama &>/dev/null; then
    AVAILABLE_MODELS=$(ollama list 2>/dev/null | tail -n +2 | awk '{print $1}')
    QWEN_MODELS=$(echo "$AVAILABLE_MODELS" | grep "qwen" || true)

    if [ -z "$QWEN_MODELS" ]; then
        warn "未检测到 qwen 模型，LLM 摘要将使用文件名回退"
    else
        echo "  已安装的模型："
        i=1
        declare -a MODEL_LIST
        while IFS= read -r m; do
            echo "    $i) $m"
            MODEL_LIST[$i]="$m"
            ((i++))
        done <<< "$QWEN_MODELS"
        echo ""
        ask "请选择模型编号（直接回车使用第 1 个）："
        read -r model_idx
        model_idx=${model_idx:-1}
        selected_model="${MODEL_LIST[$model_idx]:-${MODEL_LIST[1]}}"
        success "使用模型：$selected_model"

        mkdir -p data/config
        python -c "
import json, pathlib
cfg_path = pathlib.Path('data/config/settings.json')
cfg = json.loads(cfg_path.read_text()) if cfg_path.exists() else {}
cfg['ollama_model'] = '$selected_model'
cfg_path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2))
" 2>/dev/null || true
    fi
else
    warn "Ollama 未运行，跳过模型选择"
fi
echo ""

# ── 浏览器设置 ────────────────────────────────────────────────
echo -e "${BLUE}[5/5] 其他设置${NC}"
ask "生成后自动打开浏览器？(y/n，默认 y)"
read -r auto_open
no_open_flag=""
if [[ "$auto_open" =~ ^[Nn]$ ]]; then
    no_open_flag="--no-open"
fi
echo ""

# ── 参数汇总确认 ──────────────────────────────────────────────
echo -e "${BLUE}━━ 参数确认 ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo "  扫描目录    ：$scan_dirs"
echo "  加载方式    ：$load_mode"
echo "  聚类颗粒度  ：$granularity"
echo "  LLM 模型    ：${selected_model:-（回退文件名）}"
echo "  Whisper     ：$WHISPER_MODEL"
echo "  自动打开    ：${no_open_flag:-(是)}"
echo ""
ask "确认以上参数并开始运行？(y/n，默认 y)"
read -r confirm
if [[ "$confirm" =~ ^[Nn]$ ]]; then
    info "已取消，重新运行 bash setup.sh 重新配置"
    exit 0
fi
echo ""

# ══════════════════════════════════════════════════════════════
# 第六步：启动服务
# ══════════════════════════════════════════════════════════════
echo -e "${BLUE}━━ 第六步：启动 ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

# 检查 8000 端口是否已被占用
if lsof -i :8000 &>/dev/null; then
    warn "端口 8000 已被占用，尝试停止旧进程..."
    lsof -ti :8000 | xargs kill -9 2>/dev/null || true
    sleep 1
fi

# 启动 FastAPI 后端
info "启动后端服务（端口 8000）..."
uvicorn backend.main:app --host 127.0.0.1 --port 8000 &
BACKEND_PID=$!
sleep 2

if kill -0 $BACKEND_PID 2>/dev/null; then
    success "后端已启动 (PID: $BACKEND_PID)"
else
    error "后端启动失败，请检查 backend/main.py"
fi

# 生成图谱
info "生成知识图谱..."
python main.py \
    --scan-dirs $scan_dirs \
    --granularity "$granularity" \
    $overwrite_flag \
    --no-open

echo ""
success "图谱生成完成"
echo ""

# 打开浏览器
if [ -z "$no_open_flag" ]; then
    info "在浏览器中打开图谱..."
    sleep 1
    if [ "$(uname -s)" = "Darwin" ]; then
        open "http://127.0.0.1:8000"
    else
        xdg-open "http://127.0.0.1:8000" 2>/dev/null || \
        info "请手动打开浏览器访问：http://127.0.0.1:8000"
    fi
fi

echo ""
echo -e "${GREEN}══════════════════════════════════════════════════════${NC}"
echo -e "${GREEN}  LUMOS 已启动${NC}"
echo -e "${GREEN}══════════════════════════════════════════════════════${NC}"
echo ""
echo "  图谱地址：  http://127.0.0.1:8000"
echo "  历史图谱：  http://127.0.0.1:8000/graphs"
echo "  后端状态：  http://127.0.0.1:8000/health"
echo ""
echo "  按 Ctrl+C 停止所有服务"
echo ""

trap "echo ''; info '正在停止服务...'; kill $BACKEND_PID 2>/dev/null; success '已停止'; exit 0" INT TERM

wait $BACKEND_PID