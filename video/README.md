# Pilot Short

`python3 data.py && V=video.html,data.json,words.json,vo.mp3,pilot.mp4 node render.js` builds `pilot.mp4` from `results/backtest/BTC-USD`, `vo.mp3` and `words.json`.
Voiceover: ElevenLabs, voice "Ryan - American Documentary Narrator".

**Title:** I let an AI predict Bitcoin 73,394 times

**Description:** A paper backtest of the open-source Kronos model on 15-minute BTC candles, Jul 2024 to Nov 2026.
The $1 bet result assumes 50¢ prices and Kalshi's taker fee. With the lower maker fee the same calls came out
ahead on paper (+$593), but that assumes every order fills at 50¢. No real money. Not financial advice.

# Video 2: Strict mode

`python3 strict.py && V=strict.html,strict.json,words_strict.json,vo_strict.mp3,strict.mp4 END=44.8 node render.js`
(scene timings are fixed to this voiceover; `strict.json` is a snapshot from Dec 31, 2026).

**Title:** I only let the AI bet when it was sure

**Description:** Live paper test of Strict mode on 15-minute markets, Nov 10 to Dec 31, 2026, on seven coins.
NEAR and ZEC were dropped from Strict mode on Dec 5 for weak results and are not counted. Paper bets of $1
at Kalshi's logged prices. No real money. Not financial advice.

## Strict mode, version 2 (trading floor look, "guess first" opening)

`V=strict2.html,strict.json,words_strict2.json,vo_strict2.wav,strict2.mp4,hook.json END=52.5 node render.js`

The opening uses the BNB 02:45 UTC call of Dec 31, 2026: the latest settled Strict call when the video was made.
It was a miss. Countdown ticks and the reveal hit are generated with ffmpeg.
