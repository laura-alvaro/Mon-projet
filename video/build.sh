#!/usr/bin/env bash
# Construit la vidéo finale : images (Chromium) + bande-son (numpy) -> MP4 publiable.
set -euo pipefail
cd "$(dirname "$0")"
CFG="${1:-config.json}"
OUT="${2:-output/noel_iad_laura_alvaro.mp4}"
NB=$(python3 -c "import json,sys;print(max(1,len(json.load(open('$CFG'))['biens'])))")
python3 music.py "$NB"
node render.js "$CFG"
ffmpeg -loglevel error -y -i output/video_sans_son.mp4 -i output/bande_son.wav \
  -map 0:v -map 1:a -c:v copy -af "loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000 -c:a aac -b:a 192k \
  -movflags +faststart -shortest "$OUT"
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate:format=duration,size -of compact "$OUT"
echo "OK $OUT"
