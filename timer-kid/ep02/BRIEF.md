# EP 2: "THE GRAY LINE" - brief, shot list, character cards

**Format:** 9:16, 1080x1920, 30 fps, ~40s. **Look:** purple/orange neon, inked round-head characters, procedural painted backdrops (see ../STYLE.md).
**Hook (0-2s):** Eli's palm, the gray line, "YOU VOTED A - SAVE DAD" tag. **Ends on:** A/B question for Part 3.
**Vote link:** `script.json` has `vote` ("A" or "B"). The hook banner says what the audience picked. Both branches lead to the line.
**Rules shown:** (6) every transfer leaves a line; (2) every save has a bill (a stranger pays). Rule 4 is shown: the debt lands on the nearest unlucky stranger (the courier).

## Voice script (record each line to `vo/L01.wav` ... then run `tools/build.sh ep02 out.mp4`; timings, mouth flaps, captions and music ducking re-time themselves)
| id | who | line |
|---|---|---|
| L01 | ELI | The gray line didn't wash off. |
| L02 | ELI | It was warm. Like it was still counting. |
| L03 | ELI | Dad's number? Thirty-nine years. Still ticking. |
| L04 | DAD | Eat, kid. You look like you saw a ghost. |
| L05 | ELI | I'm fine, Dad. |
| L06 | ELI | Then I saw a boy at the crosswalk. His number said nineteen seconds. |
| L07 | ELI | A truck. A red light. He never looked. |
| L08 | ELI | Noah! |
| L09 | NOAH | Whoa! What the- |
| L10 | ELI | The number jumped. Forty years. |
| L11 | ELI | But the delivery guy across the street? His number fell off a cliff. |
| L12 | ELI | Second line. Right under the first. |
| L13 | ELI | Every line is a trade. Every trade has a bill. |
| L14 | ELI | And his number was still dropping. |
Eli: hushed, fast. Dad: tired, warm. Noah: a startled kid. (Lines are edited in `script.json`.)

## Shot list
| # | time (approx) | chip | visual | beat / FX |
|---|---|---|---|---|
| 1 | 0.0-2.0 | THE LINE | Palm close-up, gray line glows | `+1 LINE` popup, vote tag |
| 2 | 2.0-4.6 | THE MORNING | Eli sits up in bed (side view), dawn window, dust in light shafts | slow push-in, mouth flap |
| 3 | 4.6-7.4 | DAD | Kitchen, Dad's green 39y timer pops | kick + ticks |
| 4 | 7.4-11.7 | BREAKFAST | Dad quote (tagged), Eli lies "I'm fine", sweat drop | push-in |
| 5 | 11.7-15.5 | THE CROSSWALK | Eli walks up; Noah's 19-second timer, giant yellow `19` | `+1 BOY` popup |
| 6 | 15.5-18.4 | THE TRUCK | Timer counts down, Noah steps off the curb, truck creeps in | red pulse, horn |
| 7 | 18.4-20.3 | THE GRAB | Eli lunges, grabs Noah, truck rips past | kick, speed lines, shockwave |
| 8 | 20.3-22.4 | THE JUMP | Noah's timer spins up to 40y | `40 YEARS` 3D text, green flash |
| 9 | 22.4-26.3 | THE COST | Courier on his bike: 52y falls to 02d 04h | `-52 YEARS`, red flash |
| 10 | 26.3-32.0 | THE LINES | Second line scratches in under the first | "EVERY LINE = A TRADE / BILL" card |
| 11 | 32.0-34.3 | STILL DROPPING | Courier timer racing down | heartbeat, red pulse |
| 12 | 34.3-39.6 | YOUR CALL | A) SAVE THE COURIER (someone else pays) / B) LET THE CLOCK RUN | "Comment A or B for Part 3" |

## Character cards
- **Eli (12):** aviator cap + gold goggles, yellow scarf, teal jacket. Smart, guilty. Eyes go wide on shocks; sweats when lying.
- **Dad / Marcus:** red cap, stubble, blue buttoned shirt. Worn out, warm. Green timer shows 39y 364d, ticking.
- **Noah:** orange hoodie, red cap, teal backpack. Startled kid, rescued with 40 years.
- **Courier:** straw hat, orange jacket, orange bike. Innocent stranger who pays.

## Continuity note for Ep 1
Ep 1 v5 says Dad jumps to "40 years" but the neighbor who pays had "60 years". Under Rule 2 these must match. Ep 1 v6 should make the neighbor's number 40 years (or Dad's 60). Not yet changed - needs your call.
