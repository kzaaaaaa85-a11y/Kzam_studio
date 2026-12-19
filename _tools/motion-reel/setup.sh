#!/usr/bin/env bash
# Builds public/ from the repo's own media, then installs Remotion.
# Run from anywhere: bash _tools/motion-reel/setup.sh
set -e
D="$(cd "$(dirname "$0")" && pwd)"; R="$(cd "$D/../.." && pwd)"
mkdir -p "$D/public/img" "$D/public/audio"
cp "$R/media/good-coffee-poster-1.jpg" "$D/public/img/poster.jpg"
cp "$R/media/burger-craft-reel.jpg" "$D/public/img/burger.jpg"
cp "$R/media/brand/kzam-landing-page-sample.jpg" "$D/public/img/landing.jpg"
cp "$D/logo.png" "$D/public/img/logo.png"
cp "$R/_tools/fonts/Cairo.ttf" "$D/public/Cairo.ttf"
cp "$D"/audio/* "$D/public/audio/"
cd "$D" && npm install --silent
echo "ready: cd $D && npx remotion render src/index.ts KzamReel out/kzam-reel.mp4 --codec=h264 --crf=18"
