#!/usr/bin/env bash
# Rendu complet : images (Chromium) + bande son (Python) -> MP4 prêt pour Reels / TikTok
set -euo pipefail
cd "$(dirname "$0")"
OUT=$(python3 -c "import json;print(json.load(open('config.json'))['sortie'])")
mkdir -p build "$(dirname "$OUT")"
python3 audio.py config.json build/bande_son.wav
node render.js --out build/video_seule.mp4
ffmpeg -y -loglevel error -i build/video_seule.mp4 -i build/bande_son.wav \
  -map 0:v -map 1:a -c:v libx264 -preset slow -crf 19 -maxrate 16M -bufsize 32M -pix_fmt yuv420p -profile:v high -level 4.2 -af highpass=f=50,loudnorm=I=-14:TP=-1.5:LRA=7 -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart "$OUT"
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate:format=duration -of compact "$OUT"
echo "OK -> $OUT"
