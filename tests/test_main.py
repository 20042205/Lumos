"""
tests/main.py
─────────────
手动测试入口，逐个验证每个 extractor 和 indexer。
运行：python tests/main.py

每个测试块独立运行，失败不影响后续，方便逐项排查。
"""

import json
import sys
import wave
from pathlib import Path
from unittest.mock import MagicMock, patch

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

PASS = "✅"
FAIL = "❌"
SKIP = "⏭️"

results: list[tuple[str, str, str]] = []   # (测试名, 状态, 备注)


def report(name: str, passed: bool, note: str = "") -> None:
    status = PASS if passed else FAIL
    results.append((name, status, note))
    print(f"  {status}  {name}{'  → ' + note if note else ''}")


def section(title: str) -> None:
    print(f"\n{'═' * 52}")
    print(f"  {title}")
    print(f"{'═' * 52}")


# ══════════════════════════════════════════════════════════════
# 素材生成
# ══════════════════════════════════════════════════════════════

import tempfile
TMP = Path(tempfile.mkdtemp())


def make_txt() -> Path:
    p = TMP / "sample.txt"
    p.write_text(
        "LUMOS 系统测试文件\n"
        "本文件用于测试 TxtExtractor 的读取功能。\n"
        "关键词：宁静科技、知识管理、语义聚类。\n",
        encoding="utf-8",
    )
    return p


def make_pdf() -> Path | None:
    try:
        import fitz
        p   = TMP / "sample.pdf"
        doc = fitz.open()
        page = doc.new_page()
        page.insert_text(
            (50, 50),
            "LUMOS PDF 测试文件\n用于验证 PdfExtractor 正文提取。\n关键词：向量化、聚类、归档。",
        )
        doc.save(str(p))
        doc.close()
        return p
    except ImportError:
        return None


def make_image() -> Path | None:
    try:
        from PIL import Image, ImageDraw
        p   = TMP / "sample.png"
        img = Image.new("RGB", (200, 100), color=(30, 30, 30))
        draw = ImageDraw.Draw(img)
        draw.text((10, 40), "LUMOS Test Image", fill=(255, 255, 255))
        img.save(str(p))
        return p
    except ImportError:
        return None


def make_audio() -> Path:
    p = TMP / "sample.wav"
    with wave.open(str(p), "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(16000)
        wf.writeframes(b"\x00\x00" * 16000)
    return p


def make_py() -> Path:
    p = TMP / "sample.py"
    p.write_text(
        '"""\nsample.py\nLUMOS 聚类参数实验脚本。\n"""\n'
        "# 颗粒度控制\nGRANULARITY = 3\n\n"
        "def run():\n    # 执行聚类\n    pass\n",
        encoding="utf-8",
    )
    return p


def make_ino() -> Path:
    p = TMP / "sample.ino"
    p.write_text(
        "/**\n * LUMOS Totem 光效控制\n"
        " * 硬件：ESP32-S3 + WS2812B\n */\n"
        "// 呼吸灯效果\nvoid breathe() {}\n",
        encoding="utf-8",
    )
    return p


# ══════════════════════════════════════════════════════════════
# 1. TxtExtractor
# ══════════════════════════════════════════════════════════════

def test_txt():
    section("1. TxtExtractor")
    from services.extractors.txt import TxtExtractor

    txt = make_txt()
    ext = TxtExtractor()
    result = ext.extract(str(txt))

    print(f"\n  原始输出（前200字）：\n  {result[:200]}\n")

    report("返回字符串",       isinstance(result, str))
    report("内容非空",         len(result) > 0)
    report("≤2000字符",       len(result) <= 2000)
    report("包含关键词",       any(kw in result for kw in ["LUMOS", "宁静科技", "语义聚类"]))
    report("保留换行符",       "\n" in result)
    report("不存在文件返回空", ext.extract(str(TMP / "ghost.txt")) == "")


# ══════════════════════════════════════════════════════════════
# 2. PdfExtractor
# ══════════════════════════════════════════════════════════════

def test_pdf():
    section("2. PdfExtractor")
    pdf = make_pdf()

    if pdf is None:
        print(f"  {SKIP}  pymupdf 未安装，跳过（pip install pymupdf）")
        return

    from services.extractors.pdf import PdfExtractor
    ext    = PdfExtractor()
    result = ext.extract(str(pdf))

    print(f"\n  原始输出（前200字）：\n  {result[:200]}\n")

    report("返回字符串",       isinstance(result, str))
    report("内容非空",         len(result) > 0)
    report("≤2000字符",       len(result) <= 2000)
    report("包含关键词",       any(kw in result for kw in ["LUMOS", "聚类", "归档"]))
    report("不存在文件返回空", ext.extract(str(TMP / "ghost.pdf")) == "")


# ══════════════════════════════════════════════════════════════
# 3. ImageExtractor（mock Ollama）
# ══════════════════════════════════════════════════════════════

def test_image():
    section("3. ImageExtractor（Ollama mock）")
    img = make_image()

    if img is None:
        print(f"  {SKIP}  Pillow 未安装，跳过（pip install pillow）")
        return

    from services.extractors.image import ImageExtractor

    mock_resp = MagicMock()
    mock_resp.read.return_value = json.dumps({
        "message": {"content": "这是一张测试图片，显示白色文字 LUMOS Test Image。"}
    }).encode()
    mock_resp.__enter__ = lambda s: s
    mock_resp.__exit__  = MagicMock(return_value=False)

    with patch("urllib.request.urlopen", return_value=mock_resp):
        result = ImageExtractor().extract(str(img))

    print(f"\n  mock 返回内容：\n  {result}\n")

    report("返回字符串",       isinstance(result, str))
    report("内容非空",         len(result) > 0)
    report("包含mock关键词",   "LUMOS" in result or "测试图片" in result)

    # 测试 Ollama 失败时的回退
    with patch("urllib.request.urlopen", side_effect=Exception("连接失败")):
        fallback = ImageExtractor().extract(str(img))
    report("Ollama失败返回空", fallback == "")

    # 测试文件不存在
    report("不存在文件返回空", ImageExtractor().extract(str(TMP / "ghost.png")) == "")


# ══════════════════════════════════════════════════════════════
# 4. AudioExtractor（mock faster-whisper）
# ══════════════════════════════════════════════════════════════

def test_audio():
    section("4. AudioExtractor（faster-whisper mock）")
    audio = make_audio()

    from services.extractors.audio import AudioExtractor

    # mock 模型
    ext          = AudioExtractor()
    mock_model   = MagicMock()
    seg1, seg2   = MagicMock(), MagicMock()
    seg1.text    = "这是第一段转写内容"
    seg2.text    = "这是第二段转写内容"
    mock_model.transcribe.return_value = ([seg1, seg2], None)

    with patch.object(ext, "_load_model"):
        ext._model = mock_model
        result     = ext.extract(str(audio))

    print(f"\n  mock 转写内容：\n  {result}\n")

    report("返回字符串",       isinstance(result, str))
    report("内容非空",         len(result) > 0)
    report("多段内容拼接",     "第一段" in result and "第二段" in result)

    # 模型未加载时
    ext2         = AudioExtractor()
    ext2._model  = None
    with patch.object(ext2, "_load_model"):
        fallback = ext2.extract(str(audio))
    report("模型未加载返回空", fallback == "")

    # 转写异常时
    ext3         = AudioExtractor()
    mock_fail    = MagicMock()
    mock_fail.transcribe.side_effect = Exception("转写失败")
    with patch.object(ext3, "_load_model"):
        ext3._model = mock_fail
        err_result  = ext3.extract(str(audio))
    report("转写异常返回空",   err_result == "")


# ══════════════════════════════════════════════════════════════
# 5. UrlExtractor（mock trafilatura）
# ══════════════════════════════════════════════════════════════

def test_url():
    section("5. UrlExtractor（trafilatura mock）")

    from services.extractors.url import UrlExtractor

    mock_content = "LUMOS 知识管理系统介绍。支持多模态文件输入，核心技术包括 bge-m3 向量化。"

    with patch("trafilatura.fetch_url", return_value="<html>...</html>"), \
         patch("trafilatura.extract",   return_value=mock_content):
        result = UrlExtractor().extract("https://example.com")

    print(f"\n  mock 抓取内容：\n  {result}\n")

    report("返回字符串",         isinstance(result, str))
    report("内容非空",           len(result) > 0)
    report("包含关键词",         "LUMOS" in result or "bge-m3" in result)

    # fetch 失败
    with patch("trafilatura.fetch_url", return_value=None):
        fail1 = UrlExtractor().extract("https://example.com")
    report("fetch失败返回空",    fail1 == "")

    # extract 返回 None
    with patch("trafilatura.fetch_url", return_value="<html>"),\
         patch("trafilatura.extract",   return_value=None):
        fail2 = UrlExtractor().extract("https://example.com")
    report("extract为None返回空", fail2 == "")

    # 超长截断
    with patch("trafilatura.fetch_url", return_value="<html>"), \
         patch("trafilatura.extract",   return_value="x" * 3000):
        long_result = UrlExtractor().extract("https://example.com")
    report("超长内容截断≤2000",  len(long_result) <= 2000)


# ══════════════════════════════════════════════════════════════
# 6. CodeExtractor
# ══════════════════════════════════════════════════════════════

def test_code():
    section("6. CodeExtractor")

    from services.extractors.code import CodeExtractor

    py  = make_py()
    ino = make_ino()
    ext = CodeExtractor()

    py_result  = ext.extract(str(py))
    ino_result = ext.extract(str(ino))

    print(f"\n  .py 输出：\n  {py_result}\n")
    print(f"  .ino 输出：\n  {ino_result}\n")

    report(".py 包含文件名",       "sample.py"  in py_result)
    report(".py 包含注释关键词",   any(kw in py_result  for kw in ["LUMOS", "聚类", "颗粒度"]))
    report(".ino 包含文件名",      "sample.ino" in ino_result)
    report(".ino 包含块注释关键词", any(kw in ino_result for kw in ["LUMOS", "Totem", "ESP32"]))
    report(".py ≤2000字符",       len(py_result)  <= 2000)
    report(".ino ≤2000字符",      len(ino_result) <= 2000)
    report("不存在文件返回空",     ext.extract(str(TMP / "ghost.py")) == "")


# ══════════════════════════════════════════════════════════════
# 7. get_extractor 路由注册表
# ══════════════════════════════════════════════════════════════

def test_registry():
    section("7. get_extractor 路由注册表")

    from services.extractors import get_extractor, is_supported
    from services.extractors.txt   import TxtExtractor
    from services.extractors.pdf   import PdfExtractor
    from services.extractors.image import ImageExtractor
    from services.extractors.audio import AudioExtractor
    from services.extractors.code  import CodeExtractor

    report(".txt → TxtExtractor",   isinstance(get_extractor("x.txt"),  TxtExtractor))
    report(".md  → TxtExtractor",   isinstance(get_extractor("x.md"),   TxtExtractor))
    report(".pdf → PdfExtractor",   isinstance(get_extractor("x.pdf"),  PdfExtractor))
    report(".png → ImageExtractor", isinstance(get_extractor("x.png"),  ImageExtractor))
    report(".jpg → ImageExtractor", isinstance(get_extractor("x.jpg"),  ImageExtractor))
    report(".mp3 → AudioExtractor", isinstance(get_extractor("x.mp3"),  AudioExtractor))
    report(".m4a → AudioExtractor", isinstance(get_extractor("x.m4a"),  AudioExtractor))
    report(".py  → CodeExtractor",  isinstance(get_extractor("x.py"),   CodeExtractor))
    report(".ino → CodeExtractor",  isinstance(get_extractor("x.ino"),  CodeExtractor))

    report("is_supported .txt = True",  is_supported("x.txt")  is True)
    report("is_supported .xyz = False", is_supported("x.xyz")  is False)

    try:
        get_extractor("x.xyz")
        report("不支持后缀抛出 ValueError", False)
    except ValueError:
        report("不支持后缀抛出 ValueError", True)


# ══════════════════════════════════════════════════════════════
# 8. Indexer 集成测试（mock Ollama）
# ══════════════════════════════════════════════════════════════

def test_indexer():
    section("8. Indexer 集成测试")

    from services.indexer import build_index, load_index

    # 准备扫描目录
    scan_dir  = TMP / "scan"
    scan_dir.mkdir(exist_ok=True)
    (scan_dir / "file1.txt").write_text("第一个文件内容，关键词：聚类。",   encoding="utf-8")
    (scan_dir / "file2.txt").write_text("第二个文件内容，关键词：归档。",   encoding="utf-8")
    (scan_dir / "code1.py" ).write_text("# LUMOS 脚本\nGRANULARITY = 3\n", encoding="utf-8")

    index_path = TMP / "index" / "test_file_index.json"

    mock_llm_return = '{"name": "测试文件", "summary": "这是测试摘要内容。"}'

    with patch("services.indexer._check_ollama"), \
         patch("services.indexer._call_ollama", return_value=mock_llm_return) as mock_call:

        result = build_index([scan_dir], index_path=index_path)

        print(f"\n  生成记录数：{len(result)}")
        for r in result:
            print(f"  [{r['file_index']}] {Path(r['path']).name}  →  name={r['name']}")
        print()

        report("返回列表",             isinstance(result, list))
        report("记录数 = 文件数(3)",   len(result) == 3)
        report("JSON 文件已创建",      index_path.exists())
        report("file_index 连续",      [r["file_index"] for r in result] == [0, 1, 2])
        report("path 为绝对路径",      all(Path(r["path"]).is_absolute() for r in result))
        report("name 非空",            all(len(r["name"]) > 0 for r in result))
        report("summary 非空",         all(len(r["summary"]) > 0 for r in result))
        report("LLM 调用次数 = 3",     mock_call.call_count == 3)

        # 增量更新：第二次不调用 LLM
        mock_call.reset_mock()
        build_index([scan_dir], index_path=index_path)
        report("增量模式跳过已有记录", mock_call.call_count == 0)

        # 新增文件
        (scan_dir / "file3.txt").write_text("新增文件", encoding="utf-8")
        mock_call.reset_mock()
        build_index([scan_dir], index_path=index_path)
        report("新文件触发一次LLM调用", mock_call.call_count == 1)

        # overwrite 强制重新生成
        mock_call.reset_mock()
        build_index([scan_dir], index_path=index_path, overwrite=True)
        report("overwrite=True 重新生成全部", mock_call.call_count == 4)

    # load_index
    loaded = load_index(index_path)
    report("load_index 返回列表",      isinstance(loaded, list))
    report("load_index 条数一致",      len(loaded) == 4)

    # LLM 失败回退
    with patch("services.indexer._check_ollama"), \
         patch("services.indexer._call_ollama", side_effect=Exception("连接失败")):
        index_path2 = TMP / "index" / "test_fallback.json"
        fallback    = build_index([scan_dir], index_path=index_path2, overwrite=True)
    report("LLM失败 name 回退到文件名", all(len(r["name"]) > 0 for r in fallback))
    report("LLM失败 summary 为空",     all(r["summary"] == "" for r in fallback))


# ══════════════════════════════════════════════════════════════
# 汇总
# ══════════════════════════════════════════════════════════════

def summary():
    print(f"\n{'═' * 52}")
    print("  测试汇总")
    print(f"{'═' * 52}")

    passed = sum(1 for _, s, _ in results if s == PASS)
    failed = sum(1 for _, s, _ in results if s == FAIL)
    total  = passed + failed

    print(f"\n  {PASS} 通过 {passed}/{total}   {FAIL} 失败 {failed}/{total}\n")

    if failed > 0:
        print("  失败项：")
        for name, status, note in results:
            if status == FAIL:
                print(f"    {FAIL}  {name}  {note}")


if __name__ == "__main__":
    test_txt()
    test_pdf()
    test_image()
    test_audio()
    test_url()
    test_code()
    test_registry()
    test_indexer()
    summary()