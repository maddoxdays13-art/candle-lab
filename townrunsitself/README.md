# townrunsitself: free mode (7-day trial)

Lanes: **Stick Figure Studio** (animated skits), **Explainer Studio**, **Meme Works**, **Story House**, **Newsroom**.
The stick-figure format is `characters` + `skit` beats (see `SCHEMA` in `free.py`); poses: idle, wave, shock, think, point, run, laugh, sad.


Costs $0. No API keys. Spending caps are forced to $0 and the town makes no LLM calls.
Claude Code (your plan) writes the content; the town checks it, renders it, and queues it for **your** approval.
Nothing is posted automatically: you upload by hand, which also avoids any platform API approval.

## Start (Mac, one command)
```
cd candle-lab && bash townrunsitself/run.sh
```
It pulls the branch, installs ffmpeg/Pillow if missing, ingests any new daily batch, and opens the dashboard at
http://127.0.0.1:8791. Run it again each morning (stop the old one first with Ctrl+C). (Uses the Mac's built-in `say` voice; Linux uses espeak-ng.)
If git complains about local changes, commit or stash them first.

## Every day (about 10 minutes of your time)
1. A scheduled Claude Code task writes `townrunsitself/batches/day-NNN.json` each night and pushes it to the branch.
   On your computer, `bash townrunsitself/run.sh` pulls it, renders it and queues it.
   (Doing it by hand: ask Claude Code to "run the townrunsitself daily batch".)
2. Open the dashboard → **Approval** tab. Read each piece. **Approve** or **Reject**.
3. Approved items appear as **Post this by hand**: download the video/slides, paste the caption, upload to
   TikTok / Instagram / YouTube, then click **I posted it**.
4. A day or two later click a district → **Add stats** to enter views, likes and comments from the apps.

## End of the week
`python -m townrunsitself report` shows made / posted / views / likes per district.
Keep the districts that get views, drop the ones that don't, then decide what is worth paying for.

## Rules built in
- Rule-based QA (score 7+ to pass): hook length, script length, no hype phrases, no duplicate titles, **news needs sources**.
- Every caption says it is made by AI agents. Turn on each platform's own AI label for realistic content.
- Carousels (memes) go to Instagram and TikTok only; videos go to all three.
- Always check facts and sources yourself before approving. The QA cannot verify truth.
