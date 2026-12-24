"""gatekeeper run: check every tour and write the reports, charts and page. gatekeeper group 35:78 6:20: list tours that will take these people."""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

import yaml

from . import gate, source, study
from .gate import ASK, CLOSED, OPEN

log = logging.getLogger("gatekeeper")


def settings(root: Path) -> dict:
    cfg = yaml.safe_load((root / "config.yml").read_text(encoding="utf-8"))
    if not cfg["groups"] or any(not g["people"] for g in cfg["groups"].values()):
        raise ValueError("config.yml: list at least one group, each with at least one person")
    if not 0 < cfg["common_share"] <= 1 or min(cfg["light_kg"], cfg["adult"], cfg["few"], cfg["oldest_minimum"], *cfg["feature"].values()) <= 0:
        raise ValueError("config.yml: common_share must be between 0 and 1, and every other number above 0")
    return cfg


def run(root: Path) -> dict:
    from . import charts, reports, site  # slow to load, and only needed here

    cfg = settings(root)
    found = study.run(source.load(root / cfg["data"], cfg["oldest_minimum"]), cfg)
    reports.write(root / "reports", found)
    charts.draw(found, root / "assets")
    site.write_page(root / "docs" / "index.html", site.page_data(found))
    log.info("%d tours checked for %d groups", len(found["tours"]), len(found["groups"]))
    log.info("%d listings leave a question open, %d of them hold half of it", len(found["asks"]), found["asks_half"])
    return found


def group(root: Path, people: list[str], where: str | None) -> dict[str, list[dict]]:
    cfg = settings(root)
    data = source.load(root / cfg["data"], cfg["oldest_minimum"])
    who, r = [gate.person(p.split(":")) for p in people], gate.rules(cfg, data["activities"])
    if where and where not in {t["place"] for t in data["tours"]}:
        raise ValueError(f"no tours in {where}. Try one of: {', '.join(sorted({t['place'] for t in data['tours']}))}")
    out: dict[str, list[dict]] = {OPEN: [], ASK: [], CLOSED: []}
    for t in data["tours"]:
        if not where or t["place"] == where:
            state, why = gate.answer(t, who, r)
            out[state].append({**t, "why": why})
    return out


def main() -> None:
    p = argparse.ArgumentParser(prog="gatekeeper", description=__doc__)
    p.add_argument("--root", type=Path, default=Path.cwd(), help="folder with config.yml")
    todo = p.add_subparsers(dest="command", required=True)
    todo.add_parser("run", help="check every tour and write everything")
    g = todo.add_parser("group", help="check one group")
    g.add_argument("people", nargs="+", help="age:weight in kg, for example 35:78 or 30:66:expecting")
    g.add_argument("--where", help="one destination, for example bali")
    a = p.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s", stream=sys.stderr)
    logging.getLogger("matplotlib").setLevel(logging.WARNING)
    try:
        if a.command == "run":
            run(a.root)
        else:
            got = group(a.root, a.people, a.where)
            print(f"let in: {len(got[OPEN])}  ask first: {len(got[ASK])}  turned away: {len(got[CLOSED])}")
            for t in got[OPEN][:5]:
                print(f"  {t['title']} ({t['place']}, {t['reviews']} reviews)")
    except (OSError, ValueError) as e:
        log.error("%s", e)
        sys.exit(1)


if __name__ == "__main__":
    main()
