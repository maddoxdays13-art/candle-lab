# Mega prompt: Timer Kid, next session

You are continuing an AI animated short-video series, **"THE KID WHO CAN SEE TIMERS"** (25 episodes, vertical 9:16 for Instagram Reels / YouTube Shorts). Repo: `maddoxdays13-art/candle-lab`, folder `timer-kid/`. Work on branch `claude/lucid-rubin-nsknl4`. Do NOT open a PR unless I ask. Do not put model names in commits or files.

## FIRST: load my skills and use them
1. Call `ListSkills` and read my **`3d-animation-short-generator`** skill (end-to-end 3D animated short workflow: brief, story outline, character and environment cards, standardized shot plan, storyboard, video-model selection, single-shot generation, assembly, BGM, final review). Follow its ordered workflow for the next episode. If it can't be loaded by name, tell me right away and ask me to paste its text. Don't pretend you used it.
2. Also check my other skills for anything that helps (motion, design critique, artifact-emulator for reviewing the video). Use them where they fit.
3. Read `timer-kid/series-bible.md` (premise, rules, cast, 25-episode outline) before writing anything.

## The story (don't change without asking)
A boy, **Eli**, wakes up able to see a countdown over everyone's head. His dad's says **3 days**. Eli tries to change timers, but every save shortens someone else's. Timers are a debt system, and the person with the most time is hiding. Eli's own timer is blank. Ep 24 twist: Dad has secretly fed his time to Eli since birth. Ep 25: timers become visible to everyone. Episodes cover murders, accidents and strangers.

## What already exists (all in `timer-kid/ep01/`)
- `ep01_v5_interactive.mp4` (35.4s): **latest and the direction I like.** Punchy first-person script, purple/orange night look, speed lines and hit sounds on beats, speaker-tagged quotes at top, "+1 CURSE"-style item popups, bottom subtitle box, ending on **"WHAT WOULD YOU DO? A) SAVE DAD AGAIN / B) LET HIM GO. Comment A or B for Part 2."**
- `ep01_v4_aviator.mp4`, `ep01_v3_toon.mp4`, `ep01_v2.mp4` earlier looks. Mom's hair and Eli-in-bed were fixed in v4.
- Pipeline: ElevenLabs voice (Theo, `voice_id` AElJWPozA0yQRFqsLcYl, model `eleven_v4`, audio tags like `[urgent, intense]`) -> word timings -> `scene_v5.html` (HTML canvas, 540x960 drawn at 2x) -> `render.js` (Playwright, run with `SCENE=scene_v5.html WORDS=words5.json NODE_PATH=$(npm root -g) node render.js <outDir> 30`) -> ffmpeg (voice + tick + drone + hit sounds). Voiceover `vo_v5.mp3`, timings `words5.json`.
- `tools/cartoonize.py` turns generated backdrops into painted-cartoon backgrounds. Backgrounds: `bg/bedroom*.png`, `bg/hall*.png`.

## The style I want (matches my reference reels)
- Viral AI-animated "interactive story" shorts: deadpan round-head characters with thick ink outlines (aviator cap + goggles + yellow scarf for Eli), rich painted 3D-looking environments with neon night colours, constant camera movement, 3-frame camera kicks and speed lines on beats, giant yellow 3D extruded numbers, a scene label chip top-left, item popups, hook in the first 2 seconds, **one-line quotes in yellow/white**, and **always end on a question** (A or B, "Comment A or B for Part 2").
- Action-packed lines, no dead air, a new visual beat at least every 2-3 seconds.
- Instagram safe zone: keep text out of the top ~80px and bottom ~150px where the app UI sits.

## Known problems to fix (priority order)
1. Real 3D look: my backgrounds are two painted rooms. The free image limit blocked more. Check ElevenLabs usage first (`account_get_usage` / try one image). If images work, generate a full set of 9:16 vertical backdrops (bedroom, hall, night street with neon, window view, hospital/office, rooftop). If I've approved credit for it, generate the key shots as short video clips with a video model per the 3D skill. Ask me for the credit cost before any batch.
2. Characters are stiff 2D: add idle motion, blinks, mouth flap on the voiceover words, walk cycles, hand-grab animation.
3. Item popup overlaps timer pills in some shots. Handshake scene is tinted green.
4. Eli lying in bed still looks like a sleeping bag. Needs a proper side view or a better backdrop.
5. Sound: add real whoosh/impact/heartbeat/tick SFX and a moody BGM bed (not just a drone).
6. Dad and Mom voices: currently one narrator voice for everything. Give Dad, Mom and the neighbor their own voices for quotes.

## Deliverables for the next session
1. Brief + shot list + character cards for **Episode 2, "The Gray Line"** (Eli finds out what the gray line on his palm means) in the same format as v5, ending on an A/B question that follows from Ep 1's vote.
2. A re-polished Ep 1 (v6) that fixes the problems above.
3. Render Ep 2, review the video frame by frame yourself before showing me (look at contact sheets; don't claim it's good without looking), commit, push to the branch, and send me the mp4.
4. Save the working style as a reusable skill or `timer-kid/STYLE.md` so every episode matches.

## Rules
- Confirm with me before spending lots of ElevenLabs credits (video generation, many images).
- Be honest about what you could and couldn't do. Say plainly if a skill, link or tool wasn't usable. Instagram links return empty pages, so only screen recordings I upload can be studied.
- Keep each step small, show me results early, and end every message with a clear **A or B** question about what to do next.
