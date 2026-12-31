#!/bin/bash
# finish.sh <hook.mp4> <main.mp4> <out.mp4>: adds the captions (ov/) and audio.wav, output 1080x1920
set -e; cd "$(dirname "$0")"
[ -f audio.wav ] || python3 audio.py; [ -d ov ] || python3 cap.py
ffmpeg -y -loglevel error -i "$1" -i "$2" -framerate 24 -i ov/%05d.png -i audio.wav -filter_complex "[0:v][1:v]concat=n=2:v=1,scale=1080:1920:flags=lanczos,unsharp=5:5:0.4[v];[v][2:v]overlay=0:0:shortest=1,format=yuv420p" -map 3:a -c:v libx264 -crf 17 -preset slow -c:a aac -b:a 192k -movflags +faststart -shortest "$3"
