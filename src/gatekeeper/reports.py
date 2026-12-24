"""Files for the person who runs the category: results, a call list and a handoff note."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

from .gate import ASK, CLOSED, OPEN

QUESTION = {"age": "What is the youngest age you accept?", "weight": "Is there a weight limit per person?", "expecting": "Can someone who is expecting join?"}


def title(name: str) -> str:
    return " ".join(w.capitalize() for w in name.replace("-", " ").split())


def safe(text: str) -> str:
    """Stop a spreadsheet from running a supplier's title as a formula."""
    return "'" + text if text[:1] in "=+-@" else text


def sheet(wb: Workbook, name: str, head: list[str], rows: list[list], widths: list[int]):
    ws = wb.create_sheet(name)
    ws.append(head)
    for r in rows:
        ws.append(r)
    for c, w in zip(ws[1], widths, strict=True):
        c.font, c.fill = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="17405C")
        ws.column_dimensions[get_column_letter(c.column)].width = w
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    return ws


def call_list(found: dict) -> list[list]:
    return [
        [i, q["id"], safe(q["title"]), title(q["place"]), title(q["activity"]), q["reviews"], q["groups"], " ".join(QUESTION[w] for w in q["missing"])]
        for i, q in enumerate(found["asks"][: found["asks_half"]], 1)
    ]


def workbook(found: dict, out: Path) -> None:
    wb = Workbook()
    wb.remove(wb.active)
    calls = call_list(found)
    ws = sheet(
        wb,
        "Call list",
        ["Order", "Tour id", "Tour", "Destination", "Activity", "Reviews", "Groups waiting", "Ask the operator", "Weight", "Share of all questions"],
        calls,
        [8, 16, 60, 20, 18, 10, 15, 70, 11, 22],
    )
    total = sum(q["weight"] for q in found["asks"])
    for r in range(2, len(calls) + 2):
        ws[f"I{r}"] = f"=F{r}*G{r}"
        ws[f"J{r}"] = f"=SUM(I$2:I{r})/{total}"
        ws[f"J{r}"].number_format = "0%"
    names = [g["name"] for g in found["groups"].values()]
    rows = [[title(p)] + [next(c[OPEN] for c in found["coverage"] if c["place"] == p and c["group"] == k) for k in found["groups"]] for p in found["places"]]
    ws = sheet(wb, "Sure to be let in", ["Destination", *names], rows, [22] + [24] * len(names))
    end = len(rows) + 1
    ws.append(["All destinations"] + [f"=SUM({get_column_letter(i)}2:{get_column_letter(i)}{end})" for i in range(2, len(names) + 2)])
    for c in ws[end + 1]:
        c.font = Font(bold=True)
    wb.save(out)


def handoff(found: dict) -> str:
    n, g, f, u = len(found["tours"]), found["groups"], found["feature"], found["usual"]
    lines = [
        "# Handoff note",
        "",
        "## The question",
        "",
        "Can a travel group join the tour it is looking at, and if we cannot tell, whom do we ask first?",
        "",
        "## The answer",
        "",
        f"Out of {n:,} tours:",
        "",
        "| Group | Let in | Ask the operator | Turned away |",
        "|---|---|---|---|",
        *[f"| {x['name']} | {x[OPEN]:,} | {x[ASK]:,} | {x[CLOSED]:,} |" for x in g.values()],
        "",
        f"- {len(found['asks']):,} listings leave at least one group without an answer. The first {found['asks_half']} on the call list hold half of the question, weighted by reviews.",
        f"- {len([c for c in found['gaps'] if c['group'] != 'expecting'])} destination and group pairs have almost nothing sure to take that group. The expecting couple has this problem everywhere.",
        f"- The featured ten give {f['ours']['total']} group and activity matches. The ten most reviewed give {f['popular']['total']}. The most possible is {f['ceiling']}.",
        "",
        "## Do not guess a missing weight limit",
        "",
        f"I tested filling a blank with the usual limit for that activity, on {u['tested']} tours with a known limit. The typical miss was {u['miss_kg']:.0f} kg, no better than using one limit for everything ({u['plain_miss_kg']:.0f} kg). It was too high {u['too_high']:.0%} of the time, which is the unsafe direction. So a blank stays a question.",
        "",
        "## What to do next",
        "",
        "1. Ask the operators on `call_list.xlsx`, in order.",
        "2. Ask for age, weight and expecting on every new listing before it goes live.",
        "3. Show the answer before payment, not in the small print.",
        "4. Then measure cancellations and refunds before and after. This file has neither, so no saving is claimed.",
        "",
        "## Limits",
        "",
        "- The groups are made up and count equally. Change them in `config.yml` to match real bookings.",
        "- Reviews stand in for demand. They are not bookings.",
        "- The source file has no prices, dates or bookings.",
        "- The file's own links to its source pages did not open on 24 December 2026, so no limit was checked against an operator. Never use this to decide whether an activity is safe for someone.",
        f"- {found['off_topic']} titles do not mention the activity they are filed under. They are kept in the counts and left out of the featured list.",
        f"- {found['age_mistakes']} minimum age was above any sensible value and is treated as missing.",
        "- A separate minimum age for drivers is in the source but is not used.",
    ]
    return "\n".join(lines) + "\n"


def summary(found: dict) -> dict:
    slim = lambda t: {k: t[k] for k in ("id", "title", "place", "activity", "rating", "reviews")}  # noqa: E731
    f = found["feature"]
    return {
        "tours": len(found["tours"]),
        "places": len(found["places"]),
        "groups": found["groups"],
        "listings_with_questions": len(found["asks"]),
        "listings_for_half": found["asks_half"],
        "gaps": found["gaps"],
        "usual_limit_test": found["usual"],
        "off_topic": found["off_topic"],
        "age_mistakes": found["age_mistakes"],
        "activities": found["activities"],
        "feature": {"pool": f["pool"], "ceiling": f["ceiling"], **{k: {**f[k], "tours": [slim(t) for t in f[k]["tours"]]} for k in ("ours", "popular")}},
    }


def write(out: Path, found: dict) -> None:
    out.mkdir(parents=True, exist_ok=True)
    (out / "summary.json").write_text(json.dumps(summary(found), indent=1, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8", newline="\n")
    (out / "handoff.md").write_text(handoff(found), encoding="utf-8", newline="\n")
    with (out / "gate_results.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["id", "title", "destination", "activity", *found["groups"]])
        w.writerows(
            [t["id"], safe(t["title"]), t["place"], t["activity"], *(s if not why else f"{s}: {' and '.join(why)}" for s, why in t["gate"].values())] for t in found["tours"]
        )
    workbook(found, out / "call_list.xlsx")
