import argparse
import json

from .server import serve
from .town import Town


def main():
    ap = argparse.ArgumentParser(prog="townrunsitself")
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("tick", help="run N town cycles")
    t.add_argument("-n", type=int, default=1)
    s = sub.add_parser("serve", help="start the dashboard")
    s.add_argument("--port", type=int, default=8765)
    sub.add_parser("status")
    sub.add_parser("brief", help="print today's assignment (free mode)")
    i = sub.add_parser("ingest", help="ingest content packages from a JSON file (free mode)")
    i.add_argument("file")
    i.add_argument("--no-render", action="store_true")
    sub.add_parser("sync", help="ingest any batches/day-*.json not yet ingested (free mode)")
    sub.add_parser("report", help="scorecard per district")
    m = sub.add_parser("metrics", help="record stats you read from the app")
    m.add_argument("post_id", type=int)
    m.add_argument("--views", type=int, default=0)
    m.add_argument("--likes", type=int, default=0)
    m.add_argument("--comments", type=int, default=0)
    a = ap.parse_args()
    town = Town()
    if a.cmd == "tick":
        for _ in range(a.n):
            print(town.tick())
    elif a.cmd == "serve":
        serve(town, a.port)
    elif a.cmd == "brief":
        from .free import brief
        print(json.dumps(brief(town), indent=2))
    elif a.cmd == "ingest":
        from .free import ingest
        pk = json.load(open(a.file))
        for r in ingest(town, pk if isinstance(pk, list) else [pk], render=not a.no_render):
            print(("OK  " if r["ok"] else "REJECTED ") + f"{r['district']} {r['score']:g}/10 " + "; ".join(r["notes"]))
        town.tick()
    elif a.cmd == "sync":
        import glob
        import os
        from .free import ingest
        for f in sorted(glob.glob(os.path.join(os.path.dirname(__file__), "batches", "day-*.json"))):
            key = "ingested:" + os.path.basename(f)
            if town.s.get(key):
                continue
            pk = json.load(open(f))
            for r in ingest(town, pk if isinstance(pk, list) else [pk]):
                print(os.path.basename(f), ("OK  " if r["ok"] else "REJECTED ") + f"{r['district']} {r['score']:g}/10 " + "; ".join(r["notes"]))
            town.s.put(key, "1")
        town.tick()
    elif a.cmd == "report":
        from .free import report
        for r in report(town):
            print(f"{r['name']:<18} made {r['made']:>3}  posted {r['posted']:>3}  views {r['views']:>7}  likes {r['likes']:>5}  "
                  f"comments {r['comments']:>4}  views/post {r['views_per_post']:>8}  QA {r['qa']}")
    elif a.cmd == "metrics":
        print("recorded" if town.pub.record_metrics(a.post_id, a.views, a.likes, a.comments) else "no such post")
    else:
        st = town.state()
        print(f"Day {st['day']} | llm={st['llm']} | budget={st['budget']} | pending={len(st['pending'])}")


main()
