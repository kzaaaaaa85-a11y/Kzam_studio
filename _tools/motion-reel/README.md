# Kzam Studio motion reel (Remotion)

First code-made motion reel for Kzam Studio (19 Dec 2026), built with the `motion-repos` skill.
Result: `kzam-studio-motion-reel.mp4` (1080x1920, 30fps, 17 s). Ismail approved saving it.

## Shots (all cut on the music beat)

| Frames | Shot | Recipe it adapts (video-shotcraft) |
|---|---|---|
| 0-74 | Hook: "صاحب كافيه أو مطعم؟" / "لايكات كثير…" / "وطلبات قليلة؟" slam in | slam-entrance-moves (B score-slam) |
| 74-192 | Gold star flash, coffee poster spins in and freezes; "30 تصميم + كابشن" | magician-card-flourish |
| 192-295 | 3 white-flash hard cuts: burger reel, landing page, poster, with service labels | beat-cut-moves |
| 295-369 | Price: digits roll to "$49 في الشهر", "بدل 200$ لمصمم" struck | DigitRoll idea |
| 369-510 | Gold ring collapses into the logo, `kzamstudio.com`, CTA "جرّب أول سكربت مجاناً" | logo-shrink-wordmark-lockup |

## Files

- `src/Reel.tsx`: all shots, the beat list `B` and the sound cue sheet `CUES`. `src/Polish.tsx`: easing,
  grain, vignette, speed blur (copied from video-shotcraft, Apache-2.0).
- `beats.json`: beat frames from librosa (`beat_track` on house-vibez.mp3 from offset 16.07 s, ~122 BPM).
- `audio/bgm.mp3`: 18 s cut of "House Vibez" by Lily J (Mixkit Stock Music Free License, commercial use,
  no credit needed). `audio/*.wav`: sound effects synthesized with numpy (ours).
- `logo.png`: the Kzam logo with the brown background made transparent.
- Images come from `media/` (copied into `public/` by `setup.sh`).

## Render again

```bash
bash _tools/motion-reel/setup.sh
cd _tools/motion-reel
npx remotion still src/index.ts KzamReel out/f200.png --frame=200   # check one frame
npx remotion render src/index.ts KzamReel out/kzam-reel.mp4 --codec=h264 --crf=18
```

In the cloud container add `--browser-executable=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`
(check the folder name with `ls /opt/pw-browsers`). Full render takes about 75 s on 4 cores.

## Changing it

- Text: edit the strings in each scene component in `src/Reel.tsx`.
- New music: cut the track, run librosa `beat_track`, replace the `B` array, keep shot starts on `B[n]`.
- Mix: cue volumes are scaled by 0.6, music at 0.55; keep the peak under -1 dB (`ffmpeg -af volumedetect`).
- After a render, check that the cuts sit on the beat (librosa `onset_detect` on the output, error <= 3 frames).
