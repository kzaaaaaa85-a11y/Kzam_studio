---
name: history-videos
description: "Use automatically, without asking Ismail which tool to use, whenever he wants a cinematic history or story video with a strong narrator voice made with AI (Higgsfield through the `calude` connector): historical figures, battles, documentaries, narrated story reels, a faceless history YouTube channel. Triggers: فيديو تاريخي، قصة تاريخية، صلاح الدين، وثائقي، صوت راوي، قناة يوتيوب بدون وجه، فيلم سينمائي بالذكاء الاصطناعي، Skydive، Anime Studio."
---

# History videos: cinematic AI stories with a narrator

Source: Instagram reel DhY-U2lNNrM by @abdallahkhraisatt, saved at Ismail's request on 2026-12-27.
The reel shows Claude Code making a 30 s video about Saladin with Higgsfield Anime Studio (1080p, 75 credits on screen), then adding a narrator voice and synced text, then checking the last second.

Standing instruction: choose and use this on your own when the job fits. Ask only about creative direction that is unclear, and about spending credits (below).

## What the reel uses

| Part | What it is | Status |
|---|---|---|
| Higgsfield | Makes the pictures, video and voice | Connected as the `calude` MCP server. Nothing to install. |
| Skydive | OpenAI's voice control of the computer, inside the ChatGPT desktop app (macOS; Windows since 2026-12-18). It only replaces typing. | Not needed, and Claude cannot install it. Needs ChatGPT Pro (from $100/month) or Business Premium. At launch, Pro users in the EEA, UK and Switzerland were excluded. |

## Pick the route

| Job | Load first with `get_preset_instructions` |
|---|---|
| Cinematic anime look, like the reel | `/anime-studio`, then `/narration` for the narrator |
| Narrated history video or faceless channel, non-photoreal style, subtitles included | `/faceless-video` (type: History) |
| Long documentary, 10 minutes or more | `/faceless-video`, then `/faceless-video/references/history-longform` |
| No credits, or a free version is enough | the `motion-repos` skill (code-made motion) |

Follow the loaded instructions; they change, so do not work from memory.

## Steps

1. Call `get_memory` once, then `balance`.
2. Check the historical facts (names, dates, places) against sources before writing. Mark legend as legend.
3. Write the script in Arabic: a hook in the first 3 seconds, short narrator lines, one idea per scene. Use the `triple-hook` or `virality` skill for the hook.
4. Get the price with the `estimate_*_cost` tools. Tell Ismail the total credits and wait for his OK before any paid generation. One OK covers that plan only.
5. Generate, add the narrator, then burn Arabic text. Check that Arabic letters join and read right to left.
6. Look at real frames, including the last second, and check that voice, picture and text match before delivering.

Default for reels: 9:16, 30 s, 1080p. For YouTube: 16:9.

## Limits

- On 2026-12-27 the Higgsfield account was on the free plan with 0 credits. Check `balance` again each time; if it is still empty, say so and offer the script plus the free route.
- Do not start with a 15-minute film. Make a 30 s sample first, get approval, then price the long version.
- Do not depict prophets or the Prophet's companions as people unless Ismail decides otherwise; use places, light, calligraphy or silhouettes, and mention it to him.
- Make original scenes. Do not copy the creator's video.
