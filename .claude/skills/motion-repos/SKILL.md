---
name: motion-repos
description: "Use automatically, without asking Ismail first, whenever he wants a motion graphic, animated reel, explainer animation, character animation, pixel-art effect, 3D scene, physics, cinematic effects, or a product ad synced to music, made with code. Routes the job to the right one of 10 free GitHub repos (Claude Animation Base, pixelfx, Lemo Opuscar, Opus prompt libraries, react-three-rapier, react-postprocessing, three.js, Blender MCP, librosa, video-shotcraft). Triggers: موشن جرافيك، أنيميشن، اعمل فيديو، ريل متحرك، إعلان منتج، 3D، بيكسل آرت."
---

# Motion repos: 10 free GitHub tools for motion graphics with Claude

Source: the Mutqin video "اقوى 10 أدوات مجانية تخليك تعمل موشن جرافيك بـ Claude بدون After Effects" (youtu.be/N59_xAg5n5s), saved at Ismail's request on 2026-12-19.

Why: a bare prompt ("make me a motion video about X") gives a flat, cheap, obviously-AI look in most cases. The fix is not a magic prompt. Hand Claude a repo that already holds years of rules, assets and recipes, and build on it.

Ismail's standing instruction: pick and use these tools on your own when a job needs them. Do not ask him which tool to use. Ask only about the creative direction (topic, length, style) if it is unclear.

## How to use any repo

1. Clone it into a scratch or project folder: `git clone --depth 1 https://github.com/<owner>/<repo>`.
2. Read its README (and any guide file it names) before building: install steps change.
3. Build the video on top of it, render to MP4, check frames (contact sheet or stills) before showing Ismail.

The cloud container has Node, Python, Playwright's Chromium (`/opt/pw-browsers/chromium`) and can install ffmpeg with apt. For Blender use the hosted 3D Jutsu on the `calude` connector (see tool 8).

## The 10 tools, in 4 levels

### Level 1: identity and visual style (kills the generic AI look)

| # | Repo | Use it for | How |
|---|---|---|---|
| 1 | [JohnHeibel/ClaudeAnimationBase](https://github.com/JohnHeibel/ClaudeAnimationBase) | Cute character explainer reels (Clawd bot with ready emotions: happy, surprised, thinking; hats, dances), hand-drawn brush look, tech/AI explainers | p5.js + p5.brush. Needs Node, Chrome, ffmpeg. `npm install`, then read `ANIMATION_GUIDE.md` (rules: storyboard first, transitions always, something happens every scene, timing). Write scenes in `src/scenes/`, render with `node render.mjs --clip --out=out/video.mp4`. In the cloud add `--chrome=/opt/pw-browsers/chromium/...` if needed and `--soft-gl` (no GPU). Without a GPU, avoid watercolour fills (slow). Can swap the character for a new one or Ismail's reference image. |
| 2 | [patch-gg/pixelfx](https://github.com/patch-gg/pixelfx) | Pixel-art motion: fire, explosions, lightning, aurora, weather; also pixel explainers (e.g. how lightning forms). Text idea or reference image to animated pixel art | `npm i github:patch-gg/pixelfx`. 244 effects; `node tools/render.mjs <effect> --gif` or `--sheet`; custom `palette`. Has a skill for making new effects. |
| 3 | [lemomo-ai/lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar) | 99 ready film styles (paper cut, 80s anime, ink, isometric, Swiss motion, documentary/data). Good for documentary and science films | Claude Code plugin: `claude plugin marketplace add lemomo-ai/lemo-opuscar` then `claude plugin install lemo-opuscar@lemolab`; or clone and follow its README. Say: "Make a 45-second film in the <style> style about <topic>". Style index in `styles/README.md`. License CC BY 4.0: credit "Lemo-Opuscar by Lemomo (LemoLab)" when using its demo material. |
| 4 | [yihui-dev/awesome-opus5-5-videos](https://github.com/yihui-dev/awesome-opus5-5-videos) and [joeseesun/opus-video-prompts](https://github.com/joeseesun/opus-video-prompts) | Ready prompts from viral videos made with Claude Opus 5.5 (703 prompts in `prompts/` and `data/videos.json`: motion graphics, explainers, 3D, games; the second repo has 18 full prompts with notes, in Chinese) | Find a prompt close to the idea, adapt it to Ismail's topic, brand and Arabic text, then build. Use as a starting point, never copy a creator's video as is. |

### Level 2: physics and lighting

| # | Repo | Use it for | How |
|---|---|---|---|
| 5 | [pmndrs/react-three-rapier](https://github.com/pmndrs/react-three-rapier) | Real physics: falling, colliding, bouncing, stacking objects (letters falling and piling up, products dropping in) | React Three Fiber + Rapier: `npm i @react-three/rapier @react-three/fiber three`. Use only when physical motion is the point. |
| 6 | [pmndrs/react-postprocessing](https://github.com/pmndrs/react-postprocessing) | Cinema effects on a 3D/R3F scene: bloom/glow, depth of field, film grain, chromatic aberration, vignette, god rays | `npm i @react-three/postprocessing`. Add an `<EffectComposer>` with a few effects; keep it subtle. |

### Level 3: 3D

| # | Repo | Use it for | How |
|---|---|---|---|
| 7 | [mrdoob/three.js](https://github.com/mrdoob/three.js) | Any 3D in the browser: rotating products, 3D type, particles, globes, camera flythroughs | `npm i three` (or a CDN import in one HTML file). Render frames with Playwright and join with ffmpeg, or render inside Remotion (`@remotion/three`). |
| 8 | [ahujasid/mcp-for-blender](https://github.com/ahujasid/mcp-for-blender) (Blender MCP) | Full 3D scenes built by talking: modeling, materials, lights, camera, cinematic renders | DEFAULT (Ismail's decision, 2026-12-19): use the hosted Blender on his `calude` connector, 3D Jutsu (`scene_builder_3d_*` tools: real Blender 5.2 driven by Python, free to build and render). Load `get_preset_instructions` with `/3d-jutsu` first, then create or open a project and build. Do not ask him to install Blender or connect his computer, and do not set up the local Blender MCP. Paid Blender Studio (`gpu_rent` kind blender_studio) only if a job truly needs it and he approves the price. If the `calude` tools are unavailable, fall back to three.js. Community project, not from the Blender Foundation. |

### Level 4: sync and pro templates

| # | Repo | Use it for | How |
|---|---|---|---|
| 9 | [librosa/librosa](https://github.com/librosa/librosa) | Cut scenes and hit animations exactly on the music beat | `pip install librosa`. `y, sr = librosa.load(path)`; `tempo, beats = librosa.beat.beat_track(y=y, sr=sr)`; `times = librosa.frames_to_time(beats, sr=sr)`; also `librosa.onset.onset_detect` for hits. Feed the times to the video's timeline. Never guess cuts by ear. |
| 10 | [Vincentwei1021/video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft) | Product/app launch ads and YouTube motion from ready shot recipes (card stack, countdown, 3D fly-in, typing search box), beat sync, sound design | Remotion-based skill: 124 shot cards, 150 previews. `npx skills add Vincentwei1021/video-shotcraft`, or clone and link into `~/.claude/skills/video-shotcraft`. Say "Use video-shotcraft, template <name>, for my product". |

Extra (not in the video, already in Ismail's toolkit): [ManimCommunity/manim](https://github.com/ManimCommunity/manim) for math, charts and data explainers (`pip install manim`), and the `remotion-video` skill for reels and captions.

## Kzam house template (start here for Kzam reels)

`_tools/motion-reel/` holds the first approved Kzam motion reel (Remotion, 1080x1920, 17 s): hook slam, magician card flourish, beat-cut flashes, price roll, logo lockup, all on the beat, Kzam colors and Cairo font. Read its README, run `bash _tools/motion-reel/setup.sh`, then copy or edit `src/Reel.tsx` for a new reel instead of starting from zero.

## Blender 3D product journey (approved by Ismail, 2026-12-31)

`_tools/coffee-journey/` is a 22 s Blender reel built in Python: hook shot, one camera move past six machines, Arabic captions, original soundtrack, Kzam logo ending. Read its README and reuse its helpers (beans, machines, belts, bags, lights, camera path) for new product reels (burger, pizza, perfume...).

- Build with `bpy==5.3.1` from PyPI in a Python 3.13 venv. It runs in the cloud container; no install on Ismail's laptop (Intel UHD 600, useless for rendering).
- Rendering here has no GPU: 50% size with 10 samples takes about 10 s per frame, 1.5 h for 20 s. Run `_tools/blender-colab/render.py <folder> 0 --cpu` in the background; it resumes after a stop.
- Full quality: `_tools/blender-colab/blender_render.ipynb` on a free Colab GPU (not yet tried on a real GPU).
- Send test stills, then the hook with sound, before the full render ends. The hook matters most to him: a surprising true fact, readable from the first frame.

## Ready combos (pick by content type)

- Reels and quick tech explainers: Claude Animation Base + React Postprocessing.
- Documentary or science videos: Lemo Opuscar or Blender (hosted 3D Jutsu), with React Rapier for physics.
- Product or app ad: Video ShotCraft + librosa (cuts locked to the music).

## Rules

1. Choose the repo yourself from the tables; combine only when the job needs it.
2. Before building, state style, camera, lighting and timing in two lines. This structure is what stops the generic look.
3. Storyboard first, then build shot by shot, then check a contact sheet of frames before rendering the final.
4. Ismail's reel rules: real sound is mandatory (voiceover or sound effects, never silent), hook in the first seconds, he does not film himself.
5. Arabic text on screen: proper Arabic font (see `_tools/fonts`), right to left, check the rendered frames.
6. A trial means one short video only. Show a first draft early.
7. Respect each repo's license and credit lines; do not recreate someone else's video or brand.
