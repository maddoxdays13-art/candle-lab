"""Rebuild every number shown in the video from the raw backtest CSVs."""
import glob, json, pandas as pd
d = pd.concat(pd.read_csv(f) for f in sorted(glob.glob('../results/backtest/BTC-USD/*.csv'))).sort_values('ts')
# columns use 1 = up, -1 = down, 0 = skip
move = (d.close > d.last_close).astype(int) * 2 - 1   # flat counts as down, as on the dashboard
m = d.kronos != 0   # flat candles count as misses, as on the dashboard
calls, hits = int(m.sum()), int((d.kronos[m] == move[m]).sum())
# snap-back: bet against the previous candle
snap = -((d.last_close > d.prev_close).astype(int) - (d.last_close < d.prev_close).astype(int))
sm = (snap != 0) & (move != 0)
s_rate = float((snap[sm] == move[sm]).mean())
# paper trading: hold on "up", cash on "down", keep position on a skip, 0.1% per buy/sell
eq, pos, trades, curve, hold = 1.0, 0, 0, [], []
for c, l, k in zip(d.close, d.last_close, d.kronos):
    want = int(k == 1)   # skip = cash, as on the dashboard
    if want != pos: eq *= 0.999; trades += 1; pos = want
    if pos: eq *= c / l
    curve.append(eq); hold.append(c / d.last_close.iloc[0])
# $1 bets at 50c with Kalshi taker fee (break-even 51.75%)
won = (m & (d.kronos == move)).astype(float)
bet = (won - 0.5175 * m).cumsum()
step = len(d) // 400
out = dict(candles=len(d), calls=calls, hit=hits/calls, snap=s_rate, trades=trades,
           end=eq, holdEnd=hold[-1], betEnd=float(bet.iloc[-1]),
           curve=curve[::step]+[eq], hold=hold[::step]+[hold[-1]], bet=bet.tolist()[::step]+[float(bet.iloc[-1])],
           candlesShown=[[float(a),float(b)] for a,b in zip(d.last_close.iloc[-60:],d.close.iloc[-60:])])
json.dump(out, open('data.json','w'))
print({k:v for k,v in out.items() if k not in ('curve','hold','bet','candlesShown')})
