#!/bin/bash
# ============================================================
#  影音轉文字工具 — 一鍵安裝（macOS）
#  點兩下這個檔就會自動裝好所有需要的工具。
#  過程中可能會要你按 Enter 或輸入電腦密碼（安裝 Homebrew 用）。
# ============================================================
echo "================================================"
echo "   影音轉文字工具  一鍵安裝（Mac）"
echo "================================================"
echo ""

# 1) Homebrew（macOS 的套件管理器）
if ! command -v brew >/dev/null 2>&1; then
  echo "→ 安裝 Homebrew（第一次，需要一點時間）…"
  NONINTERACTIVE=1 /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
  # 讓 Apple Silicon 這個 session 立刻找得到 brew
  eval "$(/opt/homebrew/bin/brew shellenv)" 2>/dev/null || true
  # 讓以後開的終端機也找得到
  if ! grep -q 'brew shellenv' ~/.zprofile 2>/dev/null; then
    echo 'eval "$(/opt/homebrew/bin/brew shellenv)"' >> ~/.zprofile
  fi
else
  echo "→ 已有 Homebrew，略過。"
fi

# 2) 必裝工具
echo ""
echo "→ 安裝 python / ffmpeg / whisper …（必裝）"
brew install python ffmpeg openai-whisper

# 3) 選裝：線上下載 + 簡轉繁
echo ""
echo "→ 安裝 yt-dlp / opencc …（選裝）"
brew install yt-dlp opencc

# 4) 選裝：摘要（本地 LLM）
echo ""
echo "→ 安裝 Ollama 並下載摘要模型 gemma3:4b（Google）…（選裝，約 3GB）"
brew install ollama
ollama pull gemma3:4b || echo "（模型稍後可自行執行：ollama pull gemma3:4b）"

echo ""
echo "================================================"
echo "✅ 全部裝好了！"
echo "   回到工具資料夾，點兩下『點我開始_Mac.command』就能用。"
echo "================================================"
read -p "按 Enter 關閉…"
