#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
影音轉文字工具（選單版）
  1) 影片 → 逐字稿 +（可選）背景音樂              ← 做內容用
  2) 語音/音訊 → 純逐字稿（各種副檔名都吃）         ← 只要文字稿
  3) 批次：整個資料夾的音訊/影片一次全轉逐字稿
  4) 逐字稿/語音/影片 → 摘要 summary（本地 LLM，資料不外流）
跨平台（Mac / Windows 行為一致）

支援的音訊副檔名：mp3 / m4a / wav / aac / flac / ogg / opus / wma / aiff / alac
支援的影片副檔名：mp4 / mov / mkv / avi / webm / m4v / flv / wmv / mpg / ts / 3gp
（其實只要 ffmpeg 讀得到的都行，whisper 會自動處理）
"""
import os
import re
import sys
import glob
import random
import shutil
import subprocess

# ============ 設定區（可自行修改）============
MODEL = "auto"               # auto：Mac 用 turbo、Windows 用 small（CPU 跑得動）；可手動改 turbo/medium/small/large-v3
LANG = "zh"                  # 語言：zh 中文 / en 英文
OUTPUT_FORMAT = "srt"        # 輸出：srt(字幕) / txt(純文字) / vtt / all
MUSIC_VOLUME = "0.15"        # 背景音樂音量 0~1（蓋在原聲底下）
SUMMARY_MODEL = "gemma3:4b" # 摘要用的本地 LLM（需先裝 Ollama 並 pull 這個模型）
# ============================================

AUDIO_EXTS = ("mp3", "m4a", "wav", "aac", "flac", "ogg", "opus",
              "wma", "aiff", "aif", "alac")
VIDEO_EXTS = ("mp4", "mov", "mkv", "avi", "webm", "m4v", "flv",
              "wmv", "mpg", "mpeg", "ts", "3gp")
TEXT_EXTS = ("txt", "srt", "vtt")
DOC_EXTS = ("docx",)  # Word 檔（摘要模式支援）

HERE = os.path.dirname(os.path.abspath(__file__))
MUSIC_DIR = os.path.join(HERE, "music")


# ---------- 小工具 ----------
def need(tool, tip=""):
    if shutil.which(tool) is None:
        print(f"\n❌ 找不到「{tool}」。{tip or '請先看《安裝說明_Mac與Windows.md》裝好。'}")
        input("按 Enter 關閉…")
        sys.exit(1)


def clean(s):
    s = s.strip().strip('"').strip("'").strip()
    # Mac/Linux 終端機拖曳會把空格等字元跳脫成「\ 」，這裡還原
    # （Windows 路徑本來就用反斜線，不做這個處理）
    if not sys.platform.startswith("win") and "\\" in s:
        s = re.sub(r"\\(.)", r"\1", s)
    return s


def ext_of(p):
    return os.path.splitext(p)[1].lower().lstrip(".")


def ask(msg):
    return clean(input(msg))


def open_folder(p):
    try:
        if sys.platform == "darwin":
            subprocess.run(["open", p])
        elif sys.platform.startswith("win"):
            os.startfile(p)  # type: ignore[attr-defined]
    except Exception:
        pass


def outdir_for(path):
    base = os.path.splitext(os.path.basename(path))[0]
    return os.path.join(HERE, f"輸出_{base}")


def base_of(path):
    return os.path.splitext(os.path.basename(path))[0]


def download_if_url(inp):
    if inp.lower().startswith("http"):
        need("yt-dlp")
        print("🌐 下載中…（只處理你自己的、或有授權的影片！）")
        subprocess.run(
            ["yt-dlp", "-o", os.path.join(HERE, "下載影片.%(ext)s"), inp], check=True
        )
        got = sorted(glob.glob(os.path.join(HERE, "下載影片.*")), key=os.path.getmtime)
        return got[-1]
    return inp


# ---------- 核心步驟 ----------
def resolve_model():
    """MODEL=auto 時：Mac 用 turbo（M 晶片跑得快）、Windows 用 small（pip 版 whisper 只會用 CPU）。"""
    if MODEL != "auto":
        return MODEL
    return "small" if sys.platform.startswith("win") else "turbo"


def transcribe(path, outdir, fmt=None):
    os.makedirs(outdir, exist_ok=True)
    m = resolve_model()
    print(f"\n📝 轉逐字稿：{os.path.basename(path)}（模型：{m}；第一次會下載模型，請耐心等）")
    if sys.platform.startswith("win"):
        print("   ℹ️ Windows 用 CPU 跑：速度較慢是正常的；過程若出現「FP16 is not supported」")
        print("      警告也是正常訊息、不是錯誤。畫面持續有新字幕行跳出 = 還在工作，別關視窗。")
    subprocess.run(
        [
            "whisper", path,
            "--model", m,
            "--language", LANG,
            "--initial_prompt", "以下是繁體中文的內容。",
            "--output_format", fmt or OUTPUT_FORMAT,
            "--output_dir", outdir,
        ],
        check=True,
    )
    if shutil.which("opencc"):  # 有裝就自動簡轉繁
        done = 0
        for f in glob.glob(os.path.join(outdir, "*")):
            if ext_of(f) in TEXT_EXTS:
                subprocess.run(["opencc", "-c", "s2twp", "-i", f, "-o", f])
                done += 1
        if done:
            print("🔁 已簡轉繁（opencc）")


def add_music(video, outdir):
    songs = [f for e in AUDIO_EXTS for f in glob.glob(os.path.join(MUSIC_DIR, f"*.{e}"))]
    if not songs:
        print("⚠️ music 資料夾沒有音樂檔，略過配樂。（見《免費音樂授權對照表.md》）")
        return
    music = random.choice(songs)
    out_mp4 = os.path.join(outdir, f"{base_of(video)}_含背景音樂.mp4")
    print(f"🎵 配背景音樂：{os.path.basename(music)}")
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", video, "-stream_loop", "-1", "-i", music,
            "-filter_complex",
            f"[1:a]volume={MUSIC_VOLUME}[bg];"
            f"[0:a][bg]amix=inputs=2:duration=first:dropout_transition=0[a]",
            "-map", "0:v", "-map", "[a]",
            "-c:v", "copy", "-shortest", out_mp4,
        ]
    )


def read_docx(path):
    """讀出 Word (.docx) 的純文字（.docx 其實是 zip，直接解出內文，不需額外套件）。"""
    import zipfile
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml").decode("utf-8", "ignore")
    xml = xml.replace("</w:p>", "\n")
    text = re.sub(r"<[^>]+>", "", xml)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def read_text(path):
    """讀出純文字；.srt/.vtt 會自動去掉時間軸與編號。"""
    raw = open(path, encoding="utf-8", errors="ignore").read()
    if ext_of(path) in ("srt", "vtt"):
        out = []
        for ln in raw.splitlines():
            ln = ln.strip()
            if not ln or ln.isdigit() or "-->" in ln or ln.upper() == "WEBVTT":
                continue
            out.append(ln)
        return " ".join(out)
    return raw


def find_transcript(outdir, base):
    for e in TEXT_EXTS:
        p = os.path.join(outdir, f"{base}.{e}")
        if os.path.isfile(p):
            return p
    hits = [f for f in glob.glob(os.path.join(outdir, f"{base}.*")) if ext_of(f) in TEXT_EXTS]
    return hits[0] if hits else None


def ask_style():
    """問要哪種摘要。回傳 'brief' 或 'detail'。"""
    print("\n要哪種摘要？")
    print("  1) 重點摘要（預設）── 一句話重點＋條列＋可發文短摘要")
    print("  2) 詳細摘要 ── 依主題分段整理，保留細節/數據，適合會議記錄、課程筆記")
    return "detail" if ask("輸入 1 或 2（直接 Enter = 1）：") == "2" else "brief"


def summarize_text(text, style="brief"):
    """用本地 Ollama LLM 產生繁中摘要（資料不外流）。style: brief 重點 / detail 詳細。"""
    need("ollama", "摘要功能需要 Ollama（本地 LLM）。安裝方式見《安裝說明》。")
    if style == "detail":
        prompt = (
            "你是專業的中文會議記錄與內容整理專家。請閱讀下面這份逐字稿，"
            "用「繁體中文」輸出詳細整理，格式如下：\n\n"
            "【主題總覽】\n（2～3 句話說明整份內容在講什麼）\n\n"
            "【詳細整理】\n（依主題分成小節，每節有小標題；保留重要細節、數字、"
            "人名、地名、結論與理由。寧可詳細，不要遺漏；"
            "內容中沒出現的資訊（例如年份）不要自行推測補上。）\n\n"
            "【重要數據與事實】\n- 條列內容中出現的具體數字、日期、名稱\n\n"
            "【待辦與行動項目】\n- 條列有提到的下一步（沒有就寫「無」）\n\n"
            "----- 逐字稿開始 -----\n"
            f"{text}\n"
            "----- 逐字稿結束 -----\n"
        )
    else:
        prompt = (
            "你是專業的中文內容編輯。請閱讀下面這份逐字稿，用「繁體中文」輸出，格式如下：\n\n"
            "【一句話重點】\n（用一句話說完整支在講什麼）\n\n"
            "【關鍵重點】\n- 條列 3～5 點\n\n"
            "【可直接發文的摘要】\n（100 字內，口語、適合貼 FB / IG）\n\n"
            "----- 逐字稿開始 -----\n"
            f"{text}\n"
            "----- 逐字稿結束 -----\n"
        )
    print(f"🧠 用本地 LLM（{SUMMARY_MODEL}）生摘要中…（第一次載模型會久一點）")
    r = subprocess.run(
        ["ollama", "run", SUMMARY_MODEL],
        input=prompt, text=True, capture_output=True,
        encoding="utf-8", errors="replace",  # Windows 預設是 Big5，必須固定 UTF-8 否則摘要回來會爆
    )
    if r.returncode != 0:
        print("❌ 摘要失敗：", (r.stderr or "").strip()[:300])
        print(f"   請先在終端機跑：ollama pull {SUMMARY_MODEL}")
        return ""
    return r.stdout.strip()


def maybe_summarize(outdir, base):
    """轉完逐字稿後，若有裝 Ollama 就問要不要順便生摘要。"""
    if shutil.which("ollama") is None:
        return
    if ask("要順便生摘要嗎？(y/n，直接 Enter = n)：").lower() not in ("y", "yes"):
        return
    tpath = find_transcript(outdir, base)
    if not tpath:
        print("⚠️ 找不到逐字稿，略過摘要。")
        return
    style = ask_style()
    s = summarize_text(read_text(tpath), style)
    if s:
        name = "詳細摘要" if style == "detail" else "摘要"
        out = os.path.join(outdir, f"{base}_{name}.txt")
        open(out, "w", encoding="utf-8").write(s)
        print(f"\n🧾 摘要：\n{s}\n（已存檔：{out}）")


# ---------- 四種模式 ----------
def mode_video(preset):
    need("whisper")
    need("ffmpeg")
    inp = preset or ask("把影片拖進來，或貼上網址，按 Enter：\n> ")
    inp = download_if_url(inp)
    if not os.path.isfile(inp):
        print(f"❌ 找不到檔案：{inp}")
        return
    outdir = outdir_for(inp)
    transcribe(inp, outdir)
    if ask("要配背景音樂嗎？(y/n，直接 Enter = y)：").lower() in ("", "y", "yes"):
        add_music(inp, outdir)
    maybe_summarize(outdir, base_of(inp))
    print(f"\n✅ 完成！輸出在：{outdir}")
    open_folder(outdir)


def mode_audio(preset):
    need("whisper")
    inp = preset or ask(
        "把語音/音訊檔拖進來（mp3/m4a/wav/aac/flac/ogg/opus… 都行），按 Enter：\n> "
    )
    if inp.lower().startswith("http"):
        inp = download_if_url(inp)
    if not os.path.isfile(inp):
        print(f"❌ 找不到檔案：{inp}")
        return
    outdir = outdir_for(inp)
    transcribe(inp, outdir)
    maybe_summarize(outdir, base_of(inp))
    print(f"\n✅ 完成！純逐字稿在：{outdir}")
    open_folder(outdir)


def mode_batch(preset):
    need("whisper")
    folder = preset or ask("把「整個資料夾」拖進來，按 Enter：\n> ")
    if not os.path.isdir(folder):
        print(f"❌ 這不是資料夾：{folder}")
        return
    exts = AUDIO_EXTS + VIDEO_EXTS
    files = set()
    for e in exts:
        files.update(glob.glob(os.path.join(folder, f"*.{e}")))
        files.update(glob.glob(os.path.join(folder, f"*.{e.upper()}")))
    files = sorted(files)
    if not files:
        print("❌ 資料夾裡沒找到音訊/影片檔。")
        return
    outdir = os.path.join(folder, "逐字稿輸出")
    print(f"共 {len(files)} 個檔案，開始批次轉…")
    for i, f in enumerate(files, 1):
        print(f"\n[{i}/{len(files)}] {os.path.basename(f)}")
        try:
            transcribe(f, outdir)
        except subprocess.CalledProcessError:
            print(f"⚠️ 跳過（失敗）：{os.path.basename(f)}")
    print(f"\n✅ 批次完成！全部逐字稿在：{outdir}")
    open_folder(outdir)


def mode_summary(preset):
    inp = preset or ask(
        "把 逐字稿(.txt/.srt)、Word(.docx) 或 語音/影片 拖進來，按 Enter：\n> "
    )
    if inp.lower().startswith("http"):
        inp = download_if_url(inp)
    if not os.path.isfile(inp):
        print(f"❌ 找不到檔案：{inp}")
        return

    e = ext_of(inp)
    if e not in TEXT_EXTS + DOC_EXTS + AUDIO_EXTS + VIDEO_EXTS:
        print(f"❌ 不支援 .{e} 檔。摘要吃：逐字稿(.txt/.srt/.vtt)、Word(.docx)、或音檔/影片。")
        print("   （.doc 舊格式或 .pdf 請先另存成 .docx 或 .txt）")
        return

    style = ask_style()  # 先問樣式，之後轉錄再久也不用等人按鍵

    if e in TEXT_EXTS:                    # 直接給逐字稿
        outdir = outdir_for(inp)
        os.makedirs(outdir, exist_ok=True)
        text = read_text(inp)
    elif e in DOC_EXTS:                   # Word 檔 → 直接抽文字
        outdir = outdir_for(inp)
        os.makedirs(outdir, exist_ok=True)
        text = read_docx(inp)
        if not text:
            print("❌ 這個 Word 檔讀不到文字內容。")
            return
    else:                                 # 給語音/影片 → 先轉再摘要
        need("whisper")
        outdir = outdir_for(inp)
        transcribe(inp, outdir, fmt="txt")
        tpath = find_transcript(outdir, base_of(inp))
        if not tpath:
            print("❌ 轉逐字稿失敗，無法摘要。")
            return
        text = read_text(tpath)

    s = summarize_text(text, style)
    if s:
        name = "詳細摘要" if style == "detail" else "摘要"
        out = os.path.join(outdir, f"{base_of(inp)}_{name}.txt")
        open(out, "w", encoding="utf-8").write(s)
        print(f"\n🧾 摘要：\n{s}")
        print(f"\n✅ 完成！摘要已存：{out}")
        open_folder(outdir)


# ---------- 規格自檢 ----------
def get_ram_gb():
    try:
        if sys.platform.startswith("win"):
            import ctypes

            class _MS(ctypes.Structure):
                _fields_ = [("dwLength", ctypes.c_ulong),
                            ("dwMemoryLoad", ctypes.c_ulong),
                            ("ullTotalPhys", ctypes.c_ulonglong),
                            ("ullAvailPhys", ctypes.c_ulonglong),
                            ("ullTotalPageFile", ctypes.c_ulonglong),
                            ("ullAvailPageFile", ctypes.c_ulonglong),
                            ("ullTotalVirtual", ctypes.c_ulonglong),
                            ("ullAvailVirtual", ctypes.c_ulonglong),
                            ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
            m = _MS()
            m.dwLength = ctypes.sizeof(_MS)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
            return m.ullTotalPhys / (1024 ** 3)
        return os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / (1024 ** 3)
    except Exception:
        return 0.0


def check_system():
    print("🔎 規格自檢")
    ram = get_ram_gb()
    if ram >= 16:
        note = "✅ 充足（turbo OK；摘要可升級 gemma3:12b 更好）"
    elif ram >= 8:
        note = "✅ 夠用（轉文字順；摘要用預設 gemma3:4b）"
    elif ram > 0:
        note = "⚠️ 偏低 → 轉文字把 MODEL 改 small/medium；摘要用 gemma3:1b"
    else:
        note = ""
    if ram > 0:
        print(f"   記憶體：約 {ram:.0f} GB　{note}")
    tools = ["whisper", "ffmpeg", "yt-dlp", "ollama", "opencc"]
    marks = "  ".join(f"{'✅' if shutil.which(t) else '❌'} {t}" for t in tools)
    print(f"   工具：{marks}")
    if shutil.which("whisper") is None or shutil.which("ffmpeg") is None:
        print("   ❗ whisper / ffmpeg 是必裝，缺了請先跑「一鍵安裝」或看《安裝說明》。")
    if shutil.which("ollama") is None:
        print("   ℹ️ 沒裝 Ollama → 選項 4（摘要）不可用；1/2/3 轉文字不受影響。")
    if sys.platform.startswith("win"):
        print(f"   ℹ️ Windows 用 CPU 轉檔，已自動選用輕量模型（目前：{resolve_model()}）。"
              "想更準可把設定區 MODEL 改 medium（較慢）。")
    print()


# ---------- 主選單 ----------
def main():
    preset = clean(sys.argv[1]) if len(sys.argv) > 1 else ""

    print("=" * 48)
    print("       影音轉文字工具   🎬🎙️ → 📝")
    print("=" * 48)
    check_system()

    if preset:
        e = ext_of(preset)
        if os.path.isdir(preset):
            hint = "（偵測到資料夾，建議選 3）"
        elif e in TEXT_EXTS + DOC_EXTS:
            hint = "（偵測到文件/逐字稿，建議選 4 做摘要）"
        elif e in AUDIO_EXTS:
            hint = "（偵測到音訊檔，建議選 2）"
        elif e in VIDEO_EXTS:
            hint = "（偵測到影片檔，可選 1 或 2）"
        else:
            hint = ""
        print(f"已帶入：{preset} {hint}")

    print(
        """
請選擇要做什麼：
  1) 影片 → 逐字稿 +（可選）背景音樂           ← 做內容
  2) 語音/音訊 → 純逐字稿（各種副檔名都行）      ← 只要文字稿
  3) 批次：整個資料夾一次全轉逐字稿
  4) 逐字稿/Word/語音/影片 → 摘要 summary（本地，資料不外流）
  0) 離開
"""
    )
    choice = ask("輸入數字後按 Enter：")

    is_dir = os.path.isdir(preset) if preset else False
    if choice == "1":
        mode_video("" if is_dir else preset)
    elif choice == "2":
        mode_audio("" if is_dir else preset)
    elif choice == "3":
        mode_batch(preset if is_dir else "")
    elif choice == "4":
        mode_summary("" if is_dir else preset)
    else:
        print("掰掰～")
        return

    input("\n按 Enter 關閉…")


if __name__ == "__main__":
    main()
