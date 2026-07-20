@echo off
%SystemRoot%\System32\chcp.com 65001 >nul 2>nul || chcp 65001 >nul 2>nul
REM  ── Windows 啟動器 ──
REM  把檔案「拖到」這個 .bat 上放開，或點兩下再照選單操作
cd /d "%~dp0"
REM 用萬用字元找工具主程式，避免中文檔名在部分電腦上變亂碼
set "TOOL="
for %%F in (*.py) do set "TOOL=%%F"
if not defined TOOL (
  echo [X] Cannot find the tool .py file in this folder.
  pause
  exit /b
)
python "%TOOL%" %*
pause
