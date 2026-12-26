#!/bin/bash
# 用 Mac 內建語音把「腳本.txt」變成 m4a（全程本機、免費）
cd "$(dirname "$0")"
# 可先執行 say -v '?' | grep zh_TW 查看你的繁中聲音（如 Meijia）；沒有就到 系統設定 > 輔助使用 > 語音內容 下載
VOICE="${1:-Meijia}"
say -v "$VOICE" -r 175 -f 腳本.txt -o 羅達老師_skill清單.aiff
ffmpeg -y -loglevel error -i 羅達老師_skill清單.aiff -c:a aac -b:a 128k 羅達老師_skill清單.m4a 2>/dev/null \
  || afconvert -f m4af -d aac 羅達老師_skill清單.aiff 羅達老師_skill清單.m4a
rm -f 羅達老師_skill清單.aiff
echo "完成：$(pwd)/羅達老師_skill清單.m4a"
