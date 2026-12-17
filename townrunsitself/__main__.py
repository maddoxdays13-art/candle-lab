import argparse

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
    a = ap.parse_args()
    town = Town()
    if a.cmd == "tick":
        for _ in range(a.n):
            print(town.tick())
    elif a.cmd == "serve":
        serve(town, a.port)
    else:
        st = town.state()
        print(f"Day {st['day']} | llm={st['llm']} | budget={st['budget']} | pending={len(st['pending'])}")


main()
