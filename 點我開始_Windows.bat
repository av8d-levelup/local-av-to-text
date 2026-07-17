@echo off
chcp 65001 >nul
REM  ── Windows 啟動器 ──
REM  把檔案「拖到」這個 .bat 上放開，或點兩下再照選單操作
cd /d "%~dp0"
python "影音轉文字工具.py" %*
pause
