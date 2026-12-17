"""Agents: a persona + a role. All paid work goes through Ledger.check/charge."""
import re
from dataclasses import dataclass

from .config import BRAND, DISTRICTS, ROLES

NAMES = ["Ada", "Bo", "Cleo", "Dev", "Eli", "Fern", "Gus", "Hana", "Ivo", "Jun", "Kai", "Lena", "Milo",
         "Nia", "Oz", "Pia", "Quin", "Rae", "Sol", "Tess", "Uma", "Vic", "Wren", "Xan", "Yara"]

ROLE_PROMPTS = {
    "researcher": "Find ONE strong, specific content idea for your district. Give the idea, the angle and why now. Be concise.",
    "writer": "Write the script: a hook in the first 2 seconds, 3 short beats, a call to action. Plain, original words.",
    "producer": "Turn the script into a production spec: voice, visuals, length, assets needed. Be concrete and short.",
    "editor": "Write the platform title and caption with hashtags. Format exactly: TITLE: ... then CAPTION: ...",
    "qa": ("Review the piece for hook strength, accuracy, originality and brand fit. Reject anything unverified, "
           "misleading or copied. Reply exactly: SCORE: <1-10> then NOTES: <one line>."),
}


@dataclass
class Agent:
    name: str
    district: str
    role: str

    @property
    def system(self):
        d = DISTRICTS.get(self.district, {})
        return (f"You are {self.name}, the {self.role} in the '{d.get('name', self.district)}' district of the AI town "
                f"'{BRAND}'. District brief: {d.get('brief', '')} {ROLE_PROMPTS.get(self.role, '')} "
                f"Never invent facts, never impersonate real people, never use copyrighted material.")


def build_agents():
    agents, i = [], 0
    for d in DISTRICTS:
        for role in ROLES:
            agents.append(Agent(NAMES[i % len(NAMES)], d, role))
            i += 1
    return agents


def parse_score(text):
    m = re.search(r"SCORE:\s*(\d+(?:\.\d+)?)", text)
    return float(m.group(1)) if m else 0.0


def parse_title_caption(text, fallback):
    t = re.search(r"TITLE:\s*(.+)", text)
    c = re.search(r"CAPTION:\s*(.+)", text, re.S)
    return (t.group(1).strip() if t else fallback), (c.group(1).strip() if c else text.strip())
