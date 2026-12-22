#!/usr/bin/env bash
# Delivery encode: finish.sh <render.mp4> <nobgm.wav> <out basename>. TV-range bt709, loudness for social, no metadata.
set -euo pipefail
cd "$(dirname "$0")/.."
O="-map_metadata -1 -fflags +bitexact -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart"
ffmpeg -v error -y -i "$1" -af "volume=4dB,alimiter=limit=0.84:level=false" -vf scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p \
  -c:v libx264 -preset medium -crf 17 -profile:v high -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -r 30 $O "out/$3.mp4"
ffmpeg -v error -y -i "out/$3.mp4" -i "$2" -map 0:v -map 1:a -c:v copy -af "volume=6dB,alimiter=limit=0.84:level=false" $O "out/$3-nobgm.mp4"
