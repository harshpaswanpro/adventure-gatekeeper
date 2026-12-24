"""The gate: can this group join this tour? The answer is open, ask or closed."""

from __future__ import annotations

from dataclasses import dataclass

OPEN, ASK, CLOSED = "open", "ask", "closed"


@dataclass(frozen=True)
class Person:
    age: int
    kg: float
    expecting: bool = False

    def __post_init__(self) -> None:
        if not 0 <= self.age <= 110 or not 2 <= self.kg <= 300:
            raise ValueError(f"check this person: age {self.age}, {self.kg} kg")


@dataclass(frozen=True)
class Rules:
    light_kg: float
    adult: int
    weight_matters: frozenset[str]  # activities where weight limits are common


def person(raw: list) -> Person:
    if not 2 <= len(raw) <= 3 or (len(raw) == 3 and raw[2] != "expecting"):
        raise ValueError(f"write each person as age, weight and, if it applies, expecting: {raw}")
    return Person(int(raw[0]), float(raw[1]), len(raw) == 3)


def rules(cfg: dict, activities: list[dict]) -> Rules:
    common = frozenset(a["activity"] for a in activities if a["with_kg"] / a["tours"] >= cfg["common_share"])
    return Rules(cfg["light_kg"], cfg["adult"], common)


def reasons(tour: dict, who: Person, r: Rules) -> list[tuple[str, str]]:
    """What stands in this person's way, as (answer, reason)."""
    out = []
    if tour["min_age"] is None:
        if who.age < r.adult:
            out.append((ASK, "age"))
    elif who.age < tour["min_age"]:
        out.append((CLOSED, "age"))
    if tour["max_kg"] is None:
        if who.kg > r.light_kg and tour["activity"] in r.weight_matters:
            out.append((ASK, "weight"))
    elif who.kg > tour["max_kg"]:
        out.append((CLOSED, "weight"))
    if who.expecting and not tour["expecting_ok"]:
        out.append((ASK if tour["expecting_ok"] is None else CLOSED, "expecting"))
    return out


def answer(tour: dict, group: list[Person], r: Rules) -> tuple[str, list[str]]:
    """Everyone must be able to join. One firm no closes the gate, and one unknown means ask."""
    found = [x for who in group for x in reasons(tour, who, r)]
    for state in (CLOSED, ASK):
        if why := sorted({w for s, w in found if s == state}):
            return state, why
    return OPEN, []
