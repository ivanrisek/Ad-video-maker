#!/usr/bin/env bash
# Instagram feed version (4:5, 1080×1350): the Reel is composed so that y 130–1480 holds everything; crop it.
# Usage: scripts/instagram.sh  (after rendering out/cnc-quote-reel*.mp4)
set -euo pipefail
cd "$(dirname "$0")/.."
for v in "" "-nobgm"; do
  ffmpeg -v error -y -i "out/cnc-quote-reel$v.mp4" -vf "crop=1080:1350:0:130,format=yuv420p" -map 0:v -map 0:a -map_metadata -1 \
    -c:v libx264 -preset slow -crf 17 -profile:v high -r 30 -c:a copy -movflags +faststart "out/cnc-quote-instagram-4x5$v.mp4"
done
