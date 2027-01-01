#!/bin/bash
# filmlook.sh ID OUTFOLDER: looks at a finished film (web/video/film/ID.mp4): the places where blink.py finds something that vanishes for some frames (one strip for each), and 12 frames over the full film. Two pictures: blink.jpg, frames.jpg
cd "$(dirname "$0")/../.."; id=$1; O=$2; F=$PWD/web/video/film/$id.mp4; PY=~/voice-samples/.venv/bin/python; mkdir -p "$O"; rm -f "$O"/{b,f}[0-9]*.jpg "$O"/blink.jpg "$O"/frames.jpg
L=$($PY build/engine/engine/blink.py "$F" | tail -1); echo "$L"; n=0
for t in $(echo "$L" | grep -oE '[0-9]+:[0-9.]+\(' | tr -d '(' | awk -F: '{print $1*60+$2}' | head -24); do n=$((n+1)); ffmpeg -v error -y -ss "$(echo "$t-0.1" | bc)" -i "$F" -t 0.7 -vf "select='not(mod(n,3))',setpts=N/30/TB,scale=320:-1,tile=6x1" -frames:v 1 -fps_mode vfr "$O/b$(printf %02d $n).jpg" & [ $((n % 6)) = 0 ] && wait; done
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$F" | cut -d. -f1); for i in $(seq 0 11); do ffmpeg -v error -y -ss $((D * (2 * i + 1) / 24)) -i "$F" -frames:v 1 -vf scale=640:-1 "$O/f$(printf %02d $i).jpg" & done; wait
[ $n -gt 0 ] && ffmpeg -v error -y -i "$O/b%02d.jpg" -vf "tile=1x$n" -frames:v 1 "$O/blink.jpg"; ffmpeg -v error -y -i "$O/f%02d.jpg" -vf tile=3x4 -frames:v 1 "$O/frames.jpg"; ls "$O"/blink.jpg "$O"/frames.jpg
