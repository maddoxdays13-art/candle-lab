"""Freeze the Strict mode numbers used in video 2 (from the dashboard data on origin/main)."""
import json, subprocess
s = json.loads(subprocess.check_output(['git', 'show', 'origin/main:docs/data/strict.json']))
a = s['coins']['ALL']
json.dump(dict(calls=a['live']['calls'], hit=a['live']['hit_rate'], bets=a['kalshi']['bets'],
               pnl=a['kalshi']['pnl'], old=a['backtest']['check'], curve=s['curve']), open('strict.json', 'w'))
print(a['live'], a['kalshi'])
