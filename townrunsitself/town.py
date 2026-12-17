"""The town: the mayor sets a directive, each district runs its pipeline, QA gates, the publisher queues for approval."""
import time

from .agents import build_agents, parse_score, parse_title_caption
from .bus import Bus
from .config import Config, DISTRICTS, PLATFORMS
from .ledger import BudgetExceeded, Ledger
from .llm import make_llm
from .publisher import ManualBackend, Publisher
from .store import Store, today

MIN_QA = 7.0


class Town:
    def __init__(self, cfg=None, llm=None, store=None):
        self.cfg = cfg or Config.from_env()
        self.s = store or Store(self.cfg.db_path)
        self.bus = Bus(self.s)
        self.ledger = Ledger(self.s, self.cfg.daily_cap_usd, self.cfg.monthly_cap_usd)
        self.llm = llm or make_llm(self.cfg)
        backends = {p: ManualBackend(self.cfg.out_dir) for p in PLATFORMS} if self.cfg.free else None
        self.pub = Publisher(self.s, self.bus, self.cfg.require_approval, backends)
        self.agents = build_agents()
        # the Town Log lane was retired: drop its unposted items and agents
        self.s.exec("UPDATE posts SET status='rejected' WHERE district='townlog' AND status IN ('pending_approval','approved','ready_to_post')")
        self.s.exec("DELETE FROM agents WHERE district='townlog'")
        for a in self.agents:
            self.s.exec("INSERT OR IGNORE INTO agents(name,district,role,status,last_action,ts) VALUES(?,?,?,?,?,?)",
                        (a.name, a.district, a.role, "idle", "", time.time()))

    # --- helpers -------------------------------------------------------------------------------------------------
    def _agent(self, district, role):
        return next(a for a in self.agents if a.district == district and a.role == role)

    def _set(self, agent, status, last=""):
        self.s.exec("UPDATE agents SET status=?, last_action=?, ts=? WHERE name=?", (status, last[:160], time.time(), agent.name))

    def _ask(self, agent, prompt, max_tokens=400):
        """One paid LLM call. Pre-checks the cap, charges the real cost afterwards."""
        est = getattr(self.llm, "estimate", lambda *a: 0.0)(
            self.cfg.mayor_model if agent.role == "qa" else self.cfg.worker_model, max_tokens, len(prompt) + len(agent.system))
        self.ledger.check(est)
        self._set(agent, "working", prompt[:80])
        text, usd = self.llm.complete(agent.role, agent.district, agent.system, prompt, max_tokens)
        self.ledger.charge(agent.name, "llm", usd, f"{agent.district}/{agent.role}")
        self._set(agent, "idle", text.replace("\n", " "))
        return text

    def day_number(self):
        start = self.s.get("start_day")
        if not start:
            start = today()
            self.s.put("start_day", start)
        return int((time.mktime(time.strptime(today(), "%Y-%m-%d")) - time.mktime(time.strptime(start, "%Y-%m-%d"))) // 86400) + 1

    # --- pipeline ------------------------------------------------------------------------------------------------
    def run_district(self, district, directive):
        chain = ["researcher", "writer", "producer", "editor", "qa"]
        ag = {r: self._agent(district, r) for r in chain}
        idea = self._ask(ag["researcher"], f"Mayor directive: {directive}\nPropose today's idea.")
        self.bus.send(ag["researcher"].name, ag["writer"].name, district, "idea", idea)
        script = self._ask(ag["writer"], f"Idea:\n{idea}\nWrite the script.", 500)
        self.bus.send(ag["writer"].name, ag["producer"].name, district, "script", script)
        spec = self._ask(ag["producer"], f"Script:\n{script}\nWrite the production spec.")
        self.bus.send(ag["producer"].name, ag["editor"].name, district, "spec", spec)
        meta = self._ask(ag["editor"], f"Script:\n{script}\nWrite title and caption.")
        title, caption = parse_title_caption(meta, idea[:60])
        self.bus.send(ag["editor"].name, ag["qa"].name, district, "package", f"{title}\n{caption}")
        review = self._ask(ag["qa"], f"Review:\nTitle: {title}\nCaption: {caption}\nScript:\n{script}", 200)
        score = parse_score(review)
        if score < MIN_QA:
            self.bus.send(ag["qa"].name, ag["writer"].name, district, "reject", f"Rejected ({score:g}/10). {review}")
            return []
        self.bus.send(ag["qa"].name, "Postmaster", district, "approve", f"QA passed ({score:g}/10). {review}")
        ids = [self.pub.submit(district, p, title, caption, script, spec, score) for p in PLATFORMS]
        waiting = "waiting for human approval" if self.cfg.require_approval else "approved"
        self.bus.send("Postmaster", "Mayor", district, "queued", f"Queued '{title}' x{len(ids)} platforms, {waiting}.")
        return ids

    def tick(self):
        """One town cycle. Stops cleanly (and says so on the bus) the moment a spending cap is hit."""
        summary = {"queued": [], "stopped": None}
        mayor = "Mayor Nova"
        if self.cfg.free:      # free mode: content comes from ingest(); a cycle is just housekeeping
            self.pub.publish_due()
            self.bus.send("Penny (Bank)", mayor, "bank", "report", "Free mode: $0.00 spent, caps at $0. No paid calls are possible.")
            return summary
        try:
            self.ledger.check()
            directive, usd = self.llm.complete("mayor", None, "You are the mayor of an AI content town.",
                                               f"Day {self.day_number()}. Set today's directive.", 120)
            self.ledger.charge(mayor, "llm", usd, "directive")
            self.bus.send(mayor, "All districts", "hall", "directive", f"Day {self.day_number()}. {directive}")
            for d in DISTRICTS:
                summary["queued"] += self.run_district(d, directive)
        except BudgetExceeded as e:
            summary["stopped"] = str(e)
            self.bus.send("Penny (Bank)", mayor, "bank", "alert", f"Spending paused: {e}. Raise the cap to continue.")
        n = self.pub.publish_due()
        L = self.ledger.summary()
        self.bus.send("Penny (Bank)", mayor, "bank", "report",
                      f"Spent today ${L['today']:.2f} / ${L['daily_cap']:.2f}. Month ${L['month']:.2f} / ${L['monthly_cap']:.2f}. "
                      f"Revenue ${L['revenue']:.2f}. Published {len(n)} approved post(s).")
        return summary

    # --- dashboard state -----------------------------------------------------------------------------------------
    def state(self, after_id=0):
        counts = {}
        for r in self.s.q("SELECT district, status, COUNT(*) n FROM posts GROUP BY district, status"):
            counts.setdefault(r["district"], {})[r["status"]] = r["n"]
        views = {r["district"]: r["v"] for r in self.s.q(
            "SELECT p.district, COALESCE(SUM(m.views),0) v FROM posts p LEFT JOIN metrics m ON m.id=(SELECT MAX(id) FROM metrics WHERE post_id=p.id) GROUP BY p.district")}
        districts = {}
        for key, d in DISTRICTS.items():
            districts[key] = dict(name=d["name"], pos=d["pos"], brief=d["brief"], counts=counts.get(key, {}),
                                  views=views.get(key, 0),
                                  agents=self.s.q("SELECT name,role,status,last_action FROM agents WHERE district=? ORDER BY rowid", (key,)))
        return dict(brand="townrunsitself", day=self.day_number(), llm=self.llm.name, require_approval=self.cfg.require_approval,
                    budget=self.ledger.summary(), districts=districts,
                    messages=self.bus.since(after_id), pending=self.pub.pending(), ready=self.pub.ready(), free=self.cfg.free,
                    published=self.s.q("SELECT id,district,platform,title,url,dry_run FROM posts WHERE status='published' ORDER BY id DESC LIMIT 20"))
