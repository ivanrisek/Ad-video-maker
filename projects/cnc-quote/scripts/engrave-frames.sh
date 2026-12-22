#!/usr/bin/env bash
# The path-traced engraving is stored as two near-lossless clips; unpack them to the JPEG frames Remotion reads.
set -euo pipefail
cd "$(dirname "$0")/../public/engrave"
for a in tall wide; do mkdir -p $a; ffmpeg -v error -y -i engrave-$a.mp4 -start_number 0 -q:v 1 $a/%04d.jpg; done
