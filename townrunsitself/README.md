# townrunsitself: free mode (7-day trial)

Costs $0. No API keys. Spending caps are forced to $0 and the town makes no LLM calls.
Claude Code (your plan) writes the content; the town checks it, renders it, and queues it for **your** approval.
Nothing is posted automatically: you upload by hand, which also avoids any platform API approval.

## Setup (once, on your computer)
```
git clone <this repo> && cd candle-lab && git checkout claude/focused-wright-us9ynd
pip install pillow numpy       # plus ffmpeg on your PATH; espeak-ng gives a free (robotic) voice
export TOWN_LLM=free
python -m townrunsitself serve  # http://127.0.0.1:8765
```

## Every day (about 10 minutes of your time)
1. A scheduled Claude Code task writes `townrunsitself/batches/day-NNN.json` each night and pushes it to the branch.
   On your computer run `git pull && python -m townrunsitself sync` to render and queue it.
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
