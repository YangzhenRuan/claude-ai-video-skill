#!/bin/bash
# Contact sheet. usage: sheet.sh <video> <out.jpg> [start s] [length s] [fps]
set -euo pipefail
v=$1; o=$2; s=${3:-0}; f=${5:-2.5}
d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$v")
n=${4:-$(python3 -c "print(max(0.1,$d-$s))")}
rows=$(python3 -c "import math;print(max(1,math.ceil($n*$f/10)))")
ffmpeg -v error -y -ss "$s" -t "$n" -i "$v" -vf "fps=$f,scale=200:-2,tile=10x$rows" -frames:v 1 "$o"
echo "$o: 10 per row, frame i is at $s + i/$f s"
