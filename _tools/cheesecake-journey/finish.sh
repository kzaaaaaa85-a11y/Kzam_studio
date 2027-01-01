#!/bin/bash
# finish.sh <out.mp4> <audio.wav>: joins fh/ and fm/ with captions (ov/) and sound, 1080x1920
set -e; cd "$(dirname "$0")"
ffmpeg -y -loglevel error -framerate 24 -i fh/%05d.png -framerate 24 -i fm/%05d.png -framerate 24 -i ov/%05d.png -i "$2" -filter_complex "[0:v][1:v]concat=n=2:v=1,scale=1080:1920:flags=lanczos,unsharp=5:5:0.4,eq=contrast=1.06:saturation=1.12[v];[v][2:v]overlay=0:0:shortest=1,format=yuv420p" -map 3:a -c:v libx264 -crf 18 -preset medium -c:a aac -b:a 192k -movflags +faststart -shortest "$1"
