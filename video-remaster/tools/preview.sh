#!/usr/bin/env bash
# Build a phone-friendly preview of the start of a chapter: picture (1080p), mix, mux, end fade.
# usage: tools/preview.sh film/ch02_chickens UNTIL_SECONDS OUT_NAME [WORKERS]
# Footage-derived output: it goes to work/process/, which is gitignored.
set -euo pipefail
cd "$(dirname "$0")/.."
FILM="$1"; UNTIL="$2"; NAME="$3"; WORKERS="${4:-3}"
mkdir -p work/process "work/chunks/$NAME"
python3 tools/render.py "$FILM/edl.json" "work/chunks/$NAME/picture.mp4" "$WORKERS" --size=1920x1080 --preset=medium \
  --crf=18 --until="$UNTIL" --chunks="work/chunks/$NAME"
python3 tools/excerpt.py "$FILM/mix.json" "work/chunks/$NAME/mix.json" "$UNTIL" 2.0
python3 tools/mix.py "work/chunks/$NAME/mix.json" "work/chunks/$NAME/mix.wav"
FADE_AT=$(python3 -c "print(max(0.0, float('$UNTIL') - 1.5))")
ffmpeg -v error -y -i "work/chunks/$NAME/picture.mp4" -i "work/chunks/$NAME/mix.wav" -map 0:v -map 1:a \
  -vf "fade=t=out:st=$FADE_AT:d=1.5" -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -ar 48000 -t "$UNTIL" -movflags +faststart "work/process/$NAME.mp4"
ls -la "work/process/$NAME.mp4"
