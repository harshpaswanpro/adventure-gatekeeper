"""Write docs/index.html: one self-contained page, a chain of floating adventure islands with working gates."""

from __future__ import annotations

import json
from pathlib import Path

from .gate import ASK, CLOSED, OPEN
from .reports import QUESTION, title
from .source import query

# The game: one tour per line, the most reviewed that fits and has not shown its activity or destination yet.
ROUNDS = [
    ("toddler", OPEN, []),
    ("heavier", CLOSED, ["weight"]),
    ("expecting", CLOSED, ["expecting"]),
    ("ten", CLOSED, ["age"]),
    ("heavier", ASK, ["weight"]),
    ("expecting", OPEN, []),
    ("teens", ASK, ["age"]),
    ("heavier", OPEN, []),
]


def rounds(found: dict) -> list[dict]:
    out, seen = [], set()
    for group, state, why in ROUNDS:
        for i, t in enumerate(found["tours"]):
            stated = group != "heavier" or state != OPEN or t["max_kg"] is not None  # letting a heavier guest in is only a fair question when a limit is shown
            if t["on_topic"] and stated and t["gate"].get(group) == (state, why) and not {t["activity"], t["place"]} & seen:
                seen |= {t["activity"], t["place"]}
                out.append({"tour": i, "group": group, "answer": state, "why": why})
                break
    return out


def page_data(found: dict) -> dict:
    kinds, places = [a["activity"] for a in found["activities"]], found["places"]
    say = {None: 0, False: 1, True: 2}
    index = {t["id"]: i for i, t in enumerate(found["tours"])}
    f, r = found["feature"], found["rules"]
    return {
        "kinds": kinds,
        "places": [[p, title(p)] for p in places],
        "matters": sorted(r.weight_matters),
        "light": r.light_kg,
        "adult": r.adult,
        "tours": [
            [t["title"], places.index(t["place"]), kinds.index(t["activity"]), t["min_age"] or 0, t["max_kg"] or 0, say[t["expecting_ok"]], t["rating"] or 0, t["reviews"]]
            for t in found["tours"]
        ],
        "groups": found["groups"],
        "rounds": rounds(found),
        "question": QUESTION,
        "gaps": found["gaps"],
        "usual": found["usual"],
        "asks": len(found["asks"]),
        "asks_half": found["asks_half"],
        "calls": [[index[q["id"]], q["missing"], q["groups"]] for q in found["asks"][:12]],
        "off_topic": found["off_topic"],
        "feature": {
            "pool": f["pool"],
            "ceiling": f["ceiling"],
            **{k: {"tours": [index[t["id"]] for t in f[k]["tours"]], "reach": f[k]["reach"], "total": f[k]["total"]} for k in ("ours", "popular")},
        },
        "sql": query("checks"),
    }


def write_page(out: Path, data: dict) -> None:
    template = Path(__file__).with_name("site.html").read_text(encoding="utf-8")
    if template.count("/*DATA*/null") != 1:
        raise ValueError("the page template has no single data slot")
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False).replace("<", "\\u003c")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(template.replace("/*DATA*/null", text), encoding="utf-8", newline="\n")
