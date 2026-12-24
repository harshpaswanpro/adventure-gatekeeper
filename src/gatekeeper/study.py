"""What the gate shows across the whole catalogue."""

from __future__ import annotations

from collections import Counter, defaultdict
from statistics import median

from . import gate
from .gate import ASK, CLOSED, OPEN


def share(tours: list[dict], key: str) -> Counter:
    return Counter(t["gate"][key][0] for t in tours)


def by(tours: list[dict], field: str) -> dict[str, list[dict]]:
    out = defaultdict(list)
    for t in tours:
        out[t[field]].append(t)
    return dict(sorted(out.items()))


def usual_limit(tours: list[dict]) -> dict:
    """How well does "the usual limit for this activity" stand in for a missing one? Tested on destinations left out."""
    known = [t for t in tours if t["max_kg"] is not None]
    if len({t["place"] for t in known}) < 2:
        raise ValueError("need stated weight limits from at least two destinations")
    ours, plain, high = [], [], 0
    for t in known:
        others = [x for x in known if x["place"] != t["place"]]
        same = [x["max_kg"] for x in others if x["activity"] == t["activity"]]
        everyone = median(x["max_kg"] for x in others)
        guess = median(same) if len(same) >= 3 else everyone
        ours.append(abs(guess - t["max_kg"]))
        plain.append(abs(everyone - t["max_kg"]))
        high += guess > t["max_kg"]
    n = len(known)
    return {
        "tested": n,
        "miss_kg": median(ours),
        "plain_miss_kg": median(plain),
        "within_10": sum(x <= 10 for x in ours) / n,
        "plain_within_10": sum(x <= 10 for x in plain) / n,
        "too_high": high / n,
    }


def questions(tours: list[dict]) -> list[dict]:
    """Listings to fix first: how many groups hit an unanswered question, times how many people review the tour."""
    out = []
    for t in tours:
        asks = [why for state, why in t["gate"].values() if state == ASK]
        if asks:
            out.append({**t, "groups": len(asks), "missing": sorted({w for why in asks for w in why}), "weight": len(asks) * t["reviews"]})
    return sorted(out, key=lambda t: (-t["weight"], t["id"]))


def reach(chosen: list[dict], groups: dict, enough: int) -> dict[str, int]:
    """Different activities each group is sure to be able to join."""
    return {g: min(enough, len({t["activity"] for t in chosen if t["gate"][g][0] == OPEN})) for g in groups}


def allowed(chosen: list[dict], t: dict, rule: dict) -> bool:
    return sum(x["place"] == t["place"] for x in chosen) < rule["per_place"] and sum(x["activity"] == t["activity"] for x in chosen) < rule["per_activity"] and t not in chosen


def feature(tours: list[dict], groups: dict, rule: dict) -> dict:
    """Pick tours so every group has something to do, and compare with simply showing the most reviewed."""
    pool = [t for t in tours if t["on_topic"] and t["reviews"] >= rule["reviews"] and (t["rating"] or 0) >= rule["rating"]]

    def score(chosen: list[dict]) -> tuple:
        got = reach(chosen, groups, rule["enough"])
        return sum(got.values()), min(got.values()), sum(t["reviews"] for t in chosen)

    popular: list[dict] = []
    for t in pool:  # already in order of reviews
        if len(popular) < rule["slots"] and allowed(popular, t, rule):
            popular.append(t)
    if len(popular) < rule["slots"]:
        raise ValueError("too few well-reviewed tours to fill the featured list. Loosen the feature settings")
    best = list(popular)
    better = True
    while better:  # swap one tour at a time until no swap helps
        better = False
        for i in range(len(best)):
            rest = best[:i] + best[i + 1 :]
            new = max((rest[:i] + [t] + rest[i:] for t in pool if allowed(rest, t, rule)), key=score)
            if score(new) > score(best):
                best, better = new, True
    ceiling = sum(reach(pool, groups, rule["enough"]).values())  # no list of any length could beat this
    return {
        "pool": len(pool),
        "ceiling": ceiling,
        **{k: {"tours": v, "reach": reach(v, groups, rule["enough"]), "total": score(v)[0]} for k, v in (("ours", best), ("popular", popular))},
    }


def run(data: dict, cfg: dict) -> dict:
    tours, groups = data["tours"], {k: [gate.person(p) for p in g["people"]] for k, g in cfg["groups"].items()}
    r = gate.rules(cfg, data["activities"])
    for t in tours:
        t["gate"] = {k: gate.answer(t, g, r) for k, g in groups.items()}
    places, asks = by(tours, "place"), questions(tours)
    total, half, n = sum(q["weight"] for q in asks), 0, 0
    while half < total / 2:
        half += asks[n]["weight"]
        n += 1
    gaps = [{"place": p, "group": k, "tours": len(v), **{s: share(v, k)[s] for s in (OPEN, ASK, CLOSED)}} for p, v in places.items() for k in groups]
    kinds = by(tours, "activity")
    for a in data["activities"]:
        a["weight_matters"] = a["activity"] in r.weight_matters
        a["groups"] = {k: {s: share(kinds[a["activity"]], k)[s] for s in (OPEN, ASK, CLOSED)} for k in groups}
    return {
        "tours": tours,
        "activities": data["activities"],
        "places": list(places),
        "problems": data["problems"],
        "age_mistakes": data["age_mistakes"],
        "off_topic": sum(not t["on_topic"] for t in tours),
        "rules": r,
        "groups": {
            k: {
                "name": cfg["groups"][k]["name"],
                "people": cfg["groups"][k]["people"],
                **{s: share(tours, k)[s] for s in (OPEN, ASK, CLOSED)},
                "why": dict(Counter(w for t in tours if t["gate"][k][0] != OPEN for w in t["gate"][k][1])),
            }
            for k in groups
        },
        "coverage": gaps,
        "gaps": [g for g in gaps if g[OPEN] < cfg["few"]],
        "asks": asks,
        "asks_half": n,
        "usual": usual_limit(tours),
        "feature": feature(tours, groups, cfg["feature"]),
    }
