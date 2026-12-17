# Timer Kid: style guide (so every episode matches)

**Frame:** 9:16 (540x960 drawn at 2x = 1080x1920), 30 fps, 35-50s. Safe zone: nothing important in the top 80px or bottom 150px (captions sit at y~205 top and ~790 bottom).
**Look:** deadpan round-head characters, thick ink outlines (`engine/lib.js` `stick()`), purple/orange night palette with neon glows. Backdrops are procedural canvas paintings (`engine/bg.js`): layered parallax, glow lights, perspective floors, vignette. Moods: `dawn`/`night`.
**Characters:** Eli = aviator cap, goggles, yellow scarf. Dad = red cap + beard + blue shirt. Palette `OUT` in lib.js. Use `talk('WHO', t)` for lip-sync, `walk`/`walkAmp` for walk cycles, `sq` for squash, `arms` for grab/reach. Blinks and idle bob are automatic.
**Camera:** always moving (`camera()` eased push/pan + handheld drift). 3-frame kicks on beats (`KICKS`), speed lines, short white flash on every cut.
**Timers:** pill with glow; red = in danger, green = safe; giant yellow extruded text (`ext3d`) for the big number beat. Keep timers out of the caption band (y 150-260): lower the camera `cy` (about 430) when zooming in.
**Text:** narration = word-chunk pops at the top (last word yellow). Other speakers = speaker-tagged quote at the top. Bottom subtitle box = current line. `+1 ITEM` popups at y 690. Scene chip top-left (`EP nn - i/n`).
**Structure:** hook in the first 2s, a new visual beat every 2-3s, always end on A/B ("Comment A or B for Part N").
**Sound:** `tools/sfx.py` synthesizes the music bed (A-minor pad + pulse + sparse plucks, ducks under voice) and SFX (hit, whoosh, zap, chime, ping, horn, truck, drop, scratch, heart, tick) from `cues.json`.
**Pipeline:** `script.json` (lines) -> `tools/timing.py` (timeline; uses real takes in `vo/` if present) -> `engine/render.js` (Chrome frames) -> `tools/sfx.py` -> `tools/encode.swift` (mp4, no ffmpeg). One command: `tools/build.sh epNN out.mp4`.
**New episode:** copy `ep02/` (script.json + scene.html), edit lines, write shots with `S(start, end, chip, fn)` anchored on line ids, add cues to `CUEOUT`.
