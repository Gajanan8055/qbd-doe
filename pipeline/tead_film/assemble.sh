#!/usr/bin/env bash
# Mux the rendered frame sequence + Piper narration into a delivery MP4.
set -euo pipefail
cd "$(dirname "$0")"
FPS="${FPS:-25}"
OUT="${1:-tead_lipid_pocket.mp4}"

[ -d frames ] || { echo "no frames/ - run: node render.mjs --fps=$FPS --out=frames"; exit 1; }
[ -f narration.wav ] || { echo "no narration.wav - run build_audio.py first"; exit 1; }

N=$(ls frames/f*.jpg | wc -l)
echo "muxing $N frames @ ${FPS}fps + narration -> $OUT"

ffmpeg -y -v warning -stats \
  -framerate "$FPS" -i frames/f%05d.jpg \
  -i narration.wav \
  -map 0:v -map 1:a \
  -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p \
  -profile:v high -level 4.2 -movflags +faststart \
  -c:a aac -b:a 192k -ar 48000 \
  -shortest "$OUT"

echo
ffprobe -v error -show_entries format=duration,size -show_entries stream=codec_name,width,height,r_frame_rate \
  -of default=noprint_wrappers=1 "$OUT"
echo "done -> $(pwd)/$OUT"
