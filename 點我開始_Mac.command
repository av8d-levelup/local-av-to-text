#!/bin/bash
# ── Mac 啟動器 ──
# 點兩下 → 終端機打開 → 選 1/2/3 → 把檔案「拖進終端機視窗」→ 按 Enter
cd "$(dirname "$0")"
python3 "影音轉文字工具.py" "$@"
