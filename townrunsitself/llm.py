"""LLM backends. MockLLM is free and offline (dry runs, tests). ClaudeLLM spends real money, so the Ledger gates it."""
import random

TOPICS = {
    "townlog": ["How the mayor split today's budget", "The bank said no to a $40 request", "Two teams argued over a hook",
                "A draft got rejected by QA", "The town's first day with $0"],
    "explainers": ["Why airplanes leave white lines in the sky", "How a bank actually creates money",
                   "The reason your phone battery degrades", "Why the ocean is salty but rivers aren't",
                   "How GPS knows where you are"],
    "memes": ["Monday morning energy vs Friday", "Me explaining my plan vs the plan", "Group project dynamics",
              "Nobody: / My brain at 3am:", "Expectation vs reality of a 'quick task'"],
    "stories": ["The lighthouse that moved at night", "Ep 2: the door in the library basement",
                "The last train home", "A town where nobody sleeps", "The letter that arrived 20 years late"],
    "news": ["What a new chip announcement changes for you", "Why prices moved this week, in plain words",
             "What the new rule means for creators", "The biggest tech story, fact-checked",
             "Three claims going around, checked"],
}


class MockLLM:
    """Deterministic placeholder text so the whole pipeline can run for free."""
    name = "mock"

    def __init__(self, seed=None):
        self.rng = random.Random(seed)

    def complete(self, role, district, system, prompt, max_tokens=400, model=None):
        r = self.rng
        topic = r.choice(TOPICS.get(district, ["a topic"]))
        if role == "mayor":
            return f"Directive: keep every district shipping one quality piece today. Focus: {district or 'balanced'}.", 0.0
        if role == "researcher":
            return f"IDEA: {topic}. Angle: one surprising fact, explained in plain words. Why now: easy to hook in 2 seconds.", 0.0
        if role == "writer":
            return (f"HOOK: You've never been told this about '{topic}'.\nBODY: Three short beats that build to one clear point.\n"
                    f"CTA: Follow townrunsitself to see what the town makes tomorrow."), 0.0
        if role == "producer":
            return ("VOICE: warm, fast. VISUALS: 6 collage frames, caption burn-in. LENGTH: 35s. "
                    "ASSETS: [voice-over, 6 images, music bed] (not generated in dry-run)"), 0.0
        if role == "editor":
            return ("TITLE: " + topic + "\nCAPTION: " + topic + " #townrunsitself #aiagents #ai"), 0.0
        if role == "qa":
            score = 5 if r.random() < 0.2 else r.choice([7, 8, 8, 9])
            note = "Hook weak, rewrite." if score < 7 else "Clear hook, accurate, on brand."
            return f"SCORE: {score}\nNOTES: {note}", 0.0
        return "ok", 0.0


class ClaudeLLM:
    """Real Claude calls. Cost is computed from returned token usage and the configured (assumed) prices."""
    name = "claude"

    def __init__(self, cfg):
        import anthropic  # imported lazily so the mock path needs no dependency
        self.client = anthropic.Anthropic()
        self.cfg = cfg

    def estimate(self, model, max_tokens, prompt_chars):
        pin, pout = self.cfg.prices.get(model, (3.0, 15.0))
        return (prompt_chars / 3.5) * pin / 1e6 + max_tokens * pout / 1e6   # worst case, used for the pre-check

    def complete(self, role, district, system, prompt, max_tokens=400, model=None):
        model = model or (self.cfg.mayor_model if role in ("mayor", "qa") else self.cfg.worker_model)
        resp = self.client.messages.create(model=model, max_tokens=max_tokens, system=system,
                                           messages=[{"role": "user", "content": prompt}])
        text = "".join(b.text for b in resp.content if getattr(b, "type", "") == "text")
        pin, pout = self.cfg.prices.get(model, (3.0, 15.0))
        usd = resp.usage.input_tokens * pin / 1e6 + resp.usage.output_tokens * pout / 1e6
        return text, usd


class FreeLLM(MockLLM):
    """Free mode: no LLM is ever called by the town. Content arrives as finished packages (see free.py)."""
    name = "free"

    def complete(self, *a, **k):
        raise RuntimeError("free mode makes no LLM calls; use `brief` and `ingest`")


def make_llm(cfg):
    if cfg.free:
        return FreeLLM()
    if cfg.llm == "claude":
        return ClaudeLLM(cfg)
    return MockLLM(cfg.seed)
