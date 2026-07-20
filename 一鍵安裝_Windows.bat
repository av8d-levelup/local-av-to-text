@echo off
%SystemRoot%\System32\chcp.com 65001 >nul 2>nul || chcp 65001 >nul 2>nul
title 影音轉文字工具 — 一鍵安裝
REM ============================================================
REM  影音轉文字工具 — 一鍵安裝（Windows 10/11）
REM  點兩下這個檔就會自動裝好所有需要的工具。
REM ============================================================
echo ================================================
echo    影音轉文字工具  一鍵安裝（Windows）
echo ================================================
echo.

where winget >nul 2>nul
if not %errorlevel%==0 (
  echo [X] 找不到 winget。請更新 Windows 10/11，
  echo     或到 Microsoft Store 安裝「應用程式安裝程式 App Installer」後再試。
  pause
  exit /b
)

echo → 安裝 Python / FFmpeg / yt-dlp / Ollama ...
winget install -e --id Python.Python.3.12 --accept-source-agreements --accept-package-agreements
winget install -e --id Gyan.FFmpeg        --accept-source-agreements --accept-package-agreements
winget install -e --id yt-dlp.yt-dlp      --accept-source-agreements --accept-package-agreements
winget install -e --id Ollama.Ollama      --accept-source-agreements --accept-package-agreements

echo.
where python >nul 2>nul
if %errorlevel%==0 (
  echo → 安裝 openai-whisper ...
  python -m pip install -U openai-whisper
  where ollama >nul 2>nul && ( echo → 下載摘要模型 gemma3:4b ... & ollama pull gemma3:4b )
  echo.
  echo ================================================
  echo [OK] 全部裝好了！點兩下「點我開始_Windows.bat」開始用。
  echo ================================================
) else (
  echo.
  echo [!] Python 剛裝好，系統 PATH 還沒更新。
  echo     請「關閉這個視窗、重新開啟」後，再點兩下本檔一次，
  echo     就會自動裝好 whisper 完成安裝。
)
pause
