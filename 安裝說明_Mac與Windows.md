# 安裝說明（Mac & Windows）

這套工具用到的都是**免費開源**程式：

| 程式 | 做什麼 | 必裝？ |
|---|---|:---:|
| **Python** | 跑一鍵腳本、也是 whisper 的底 | ✅ |
| **openai-whisper** | 聲音 → 文字（逐字稿 / 字幕） | ✅ |
| **ffmpeg** | 抽音訊、配背景音樂、轉檔 | ✅ |
| **yt-dlp** | 從線上網址下載影片（只處理有使用權的） | 選 |
| **opencc** | 簡體 → 繁體（讓中文一定是繁體） | 選 |
| **Ollama** | 本地 LLM，做**摘要 summary**（資料不外流） | 選（要用選項 4 才需要） |

裝一次就好。之後每次用，只要點啟動器。

---

## 🍎 Mac 安裝（約 10 分鐘）

打開「終端機」（Terminal），貼上：

```bash
# 1) 安裝 Homebrew（已裝過可跳過）
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# 2) 必裝：一次裝好
brew install python ffmpeg openai-whisper

# 3) 選裝：線上下載 + 簡轉繁
brew install yt-dlp opencc

# 4) 選裝：摘要功能（本地 LLM）
brew install ollama
ollama pull gemma3:4b      # 電腦記憶體小改用 gemma3:1b
```

**使用**：點兩下 `點我開始_Mac.command` → 終端機打開後，**選 1/2/3/4**，
再把檔案**拖進終端機視窗**（會自動貼上路徑）→ 按 Enter。

> 第一次點 `.command` 若出現「無法打開，來自未識別的開發者」：
> 系統設定 → 隱私權與安全性 → 仍要打開；或在檔案上按右鍵 → 打開。

---

## 🪟 Windows 安裝（約 15 分鐘）

打開「終端機」或「PowerShell」，貼上：

```powershell
# 1) 必裝
winget install -e --id Python.Python.3.12
winget install -e --id Gyan.FFmpeg

# 2) 關掉再重開終端機，然後裝 whisper
pip install -U openai-whisper

# 3) 選裝：線上下載
winget install -e --id yt-dlp.yt-dlp

# 4) 選裝：摘要功能（本地 LLM）
winget install -e --id Ollama.Ollama
ollama pull gemma3:4b      # 電腦記憶體小改用 gemma3:1b
```

**使用**：把檔案**拖到** `點我開始_Windows.bat` 上放開；或點兩下再照選單操作。

> 💡 Windows 上 whisper 一律用 CPU 跑（pip 版本就是如此），所以工具**預設自動選用輕量的 `small` 模型**，
> 速度可接受、中文夠用。想更準可把設定區 `MODEL` 改 `medium`（較慢）。

---

## 🧭 四個選項在做什麼

| 選項 | 用途 | 需要 |
|:---:|---|---|
| **1** | 影片 → 逐字稿 +（可選）背景音樂 | whisper, ffmpeg |
| **2** | 語音/音訊 → **純逐字稿**（mp3/m4a/wav/aac/flac/ogg/opus… 都行） | whisper |
| **3** | 批次：整個資料夾一次全轉 | whisper |
| **4** | 逐字稿/語音/影片 → **摘要 summary** | whisper（給媒體時）+ Ollama |

選 1、2 轉完，若有裝 Ollama 會問你「要不要順便生摘要」。
摘要可選 **重點摘要**（發文用）或 **詳細摘要**（會議記錄/課程筆記用，分段保留細節）。

---

## 🧪 裝完測一下

```bash
whisper --help
ffmpeg -version
ollama --version      # 有裝摘要功能才需要
```

---

## ⚙️ 想調整？改 `影音轉文字工具.py` 最上面的「設定區」

```python
MODEL = "auto"               # auto：Mac 用 turbo、Windows 用 small；可手動改 turbo/medium/small
LANG = "zh"                  # 英文影片改 en
OUTPUT_FORMAT = "srt"        # 要純文字稿改 txt；全都要改 all
MUSIC_VOLUME = "0.15"        # 音樂太大聲就調小
SUMMARY_MODEL = "gemma3:4b" # 摘要模型；小電腦改 gemma3:1b
```

---

## 🔄 已經裝過舊版？三步更新（不用重裝任何程式）

1. **重新下載最新版**：GitHub 點綠色 `Code` → `Download ZIP`（或跟羅達拿最新 zip）
2. **解壓縮成新資料夾**，把「舊資料夾 `music/` 裡你自己放的音樂」拖進新資料夾的 `music/`
3. **以後都用新資料夾**，舊資料夾可整個刪掉

> - whisper / ffmpeg / Ollama 這些程式**都不用重裝**，模型也不用重新下載。
> - 舊版摘要用的是 qwen 模型，新版改用 **Google Gemma**：跑 `ollama pull gemma3:4b` 下載新模型；
>   想釋放空間可再跑 `ollama rm qwen2.5:7b` 把舊的刪掉。

---

## 🗑 想解除安裝？（完整移除教學）

這套工具**沒有偷藏任何東西**，就三個地方：工具資料夾、幾個開源程式、模型快取。照下面做就 100% 乾淨。

### 🍎 Mac

```bash
# 1) 刪工具資料夾（連同你的逐字稿輸出，記得先備份要留的）
#    → 直接把整個資料夾拖到垃圾桶即可

# 2) 刪 whisper 模型快取（約 1.5GB）
rm -rf ~/.cache/whisper

# 3) 移除程式（只刪這套工具專用的）
brew uninstall openai-whisper yt-dlp opencc

# 4) 有裝摘要功能才需要：停掉 Ollama 並刪模型（模型佔好幾 GB）
brew services stop ollama
brew uninstall ollama
rm -rf ~/.ollama
```

### 🪟 Windows

```powershell
# 1) 刪工具資料夾 → 直接資源回收桶

# 2) 刪 whisper 模型快取（約 1.5GB）
rd /s /q "%USERPROFILE%\.cache\whisper"

# 3) 移除程式
pip uninstall openai-whisper
winget uninstall yt-dlp.yt-dlp

# 4) 有裝摘要功能才需要：移除 Ollama 並刪模型
winget uninstall Ollama.Ollama
rd /s /q "%USERPROFILE%\.ollama"
```

> ⚠️ **ffmpeg 和 Python 建議留著**：很多其他軟體也會用到它們，移除可能影響別的程式。
> 真的確定沒別的東西在用，再跑 `brew uninstall ffmpeg python` / `winget uninstall Gyan.FFmpeg Python.Python.3.12`。

---

## ❓常見問題

**Q：`turbo is not a valid model`？**
→ whisper 版本較舊。跑 `pip install -U openai-whisper`；或把 `MODEL` 改 `large-v3`。

**Q：出現 `FP16 is not supported on CPU; using FP32 instead`？**
→ **這不是錯誤！** 只是提示你的電腦沒有 NVIDIA 顯卡、whisper 改用 CPU 模式跑。
　每台無獨顯的電腦都會顯示，放心等它跑完即可。

**Q：轉到一半好像卡住／沒轉完？**
→ CPU 跑 `turbo` 模型慢又吃記憶體（長影片尤其明顯）。把設定區 `MODEL` 改成 `small` 會快非常多。
　判斷方法：畫面持續有新的字幕行跳出來＝還在工作，**不要關視窗**；
　第一次執行要先下載 1.5GB 模型，也會看起來像卡住，屬正常。

**Q：中文轉出來是簡體？**
→ 裝 `opencc`（見上）會自動簡轉繁；不裝也已用提示詞盡量產繁體。

**Q：摘要（選項 4）說找不到 ollama / 連不上？**
→ 先確認裝了 Ollama 並 `ollama pull gemma3:4b`。
　Mac 若連不上，另開一個終端機跑 `ollama serve` 讓它在背景跑。

**Q：摘要很慢 / 記憶體不夠？**
→ 把 `SUMMARY_MODEL` 改成 `gemma3:1b`（小很多）。

**Q：Windows 點 .bat 出現 `'chcp' 不是內部或外部命令` 或亂碼 `Invalid argument`？**
→ 舊版啟動檔的 bug（少數電腦的 PATH 設定會觸發），**下載最新版就修好了**。
　急用的話：在工具資料夾按 Shift+右鍵 →「在此處開啟 PowerShell」→ 輸入
　`python .\影音轉文字工具.py` 直接跑。

**Q：可以轉線上影片嗎？**
→ 可貼網址，但**只限你自己的、或有授權的影片**。抓別人的再利用＝侵權。

**Q：檔案丟進工具，原檔的時間／內容會被改到嗎？**
→ **不會。** 工具對你的原檔**只讀取、不改寫**，時間戳與內容都不會動。
　（補充：複製、LINE 傳送、上傳雲端會讓檔案時間變成傳輸當下——那是作業系統行為，
　想保留原始時間，最穩的做法是**先壓成 zip 再傳**，解壓縮後時間會還原。）

**Q：這些會不會上傳我的檔案？**
→ **不會。** 轉文字、配樂、摘要**全部在你自己電腦上算**，不連任何雲端伺服器。
