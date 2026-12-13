#!/usr/bin/env bash
# Before/after clip for the process reel, stacked for a phone screen: the untouched
# source frames of the same cut on top (tools/raw_variant.py + render.py), the finished
# edit underneath, the finished mix as sound.
# usage: tools/before_after.sh RAW.mp4 FINAL.mp4 SECONDS OUT.mp4
# Footage-derived output: keep OUT under work/ (gitignored).
set -euo pipefail
cd "$(dirname "$0")/.."
RAW="$1"; FINAL="$2"; DUR="$3"; OUT="$4"
FONT="tools/fonts/Inter-SemiBold.ttf"
FADE_AT=$(python3 -c "print(max(0.0, float('$DUR') - 0.8))")
LAB="fontfile=$FONT:fontsize=30:fontcolor=white@0.95:x=30:y=26:box=1:boxcolor=black@0.55:boxborderw=12"
ffmpeg -v error -y -i "$RAW" -i "$FINAL" -filter_complex "\
[0:v]trim=0:$DUR,setpts=PTS-STARTPTS,scale=1080:608,drawtext=$LAB:text='BEFORE   raw footage'[top];\
[1:v]trim=0:$DUR,setpts=PTS-STARTPTS,scale=1080:608,drawtext=$LAB:text='AFTER   the edit'[bot];\
[top]pad=1080:616:0:0:black[topp];\
[topp][bot]vstack=inputs=2,fade=t=out:st=$FADE_AT:d=0.8,format=yuv420p[v];\
[1:a]atrim=0:$DUR,asetpts=PTS-STARTPTS,afade=t=out:st=$FADE_AT:d=0.8[a]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset medium -crf 20 -c:a aac -b:a 192k -ar 48000 \
  -movflags +faststart "$OUT"
ls -la "$OUT"
