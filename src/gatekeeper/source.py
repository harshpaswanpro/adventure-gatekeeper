"""Read the tour file, check it, and tidy it."""

from __future__ import annotations

from pathlib import Path

import duckdb

COLUMNS = {
    "id": "VARCHAR",
    "title": "VARCHAR",
    "destination": "VARCHAR",
    "activity_type": "VARCHAR",
    "weight_limit_kg": "DOUBLE",
    "weight_limit_lbs": "DOUBLE",
    "min_age": "INTEGER",
    "driver_min_age": "INTEGER",
    "pregnancy_ok": "BOOLEAN",
    "rating": "DOUBLE",
    "reviews": "INTEGER",
    "canonical_url": "VARCHAR",
}

# Words that show a title really is about the activity it is filed under. "Bars Unknown: Vegas Strip Speakeasies" is filed under scuba.
WORDS = {
    "atv": "atv quad",
    "boat": "boat cruise sail yacht catamaran ship ferry charter island lagoon",
    "buggy": "buggy buggies utv dune razor polaris can-am off-road",
    "bungee": "bungee bungy swing jump",
    "canyoning": "canyon abseil rappel waterfall",
    "cave": "cave cavern cenote grotto lava",
    "dog-sledding": "dog husky huskies sled mush",
    "dolphins": "dolphin",
    "helicopter": "helicopter heli",
    "horseback": "horse riding equestrian",
    "hot-air-balloon": "balloon",
    "jet-ski": "jet-ski jetski jet waverunner",
    "kayaking": "kayak canoe paddle",
    "paragliding": "paraglid tandem",
    "parasailing": "parasail",
    "rafting": "raft tubing",
    "scuba": "scuba div snuba padi",
    "segway": "segway",
    "skydiving": "skydiv sky",
    "snorkeling": "snorkel reef",
    "snowmobile": "snowmobil",
    "submarine": "submarine semi-sub sub underwater",
    "surfing": "surf",
    "whale-watching": "whale",
    "zipline": "zip canopy",
}


def query(name: str) -> str:
    text = Path(__file__).with_name("queries.sql").read_text(encoding="utf-8")
    parts = dict(p.split("\n", 1) for p in text.split("-- name: ")[1:])
    return parts[name].strip()


def rows(con: duckdb.DuckDBPyConnection, sql: str, args: dict | None = None) -> list[dict]:
    got = con.execute(sql, args or {})
    names = [d[0] for d in got.description]
    return [dict(zip(names, r, strict=True)) for r in got.fetchall()]


def on_topic(tour: dict) -> bool:
    return any(w in tour["title"].lower() for w in WORDS[tour["activity"]].split())


def load(file: Path, oldest: int) -> dict:
    """The tidy tours, a summary per activity, and what the checks found. Raises if the file cannot be trusted."""
    if not file.is_file():
        raise FileNotFoundError(f"no tour file at {file}")
    with duckdb.connect() as con:
        con.execute("CREATE TABLE raw AS SELECT * FROM read_csv($file, header = true, columns = $columns)", {"file": str(file), "columns": COLUMNS})
        problems = {r["problem"]: r["rows"] for r in rows(con, query("checks"))}
        if any(problems.values()):
            raise ValueError("the tour file failed its checks: " + "; ".join(f"{k}: {v}" for k, v in problems.items() if v))
        tours = rows(con, query("clean"), {"oldest": oldest})
        if not tours:
            raise ValueError("the tour file is empty")
        if new := {t["activity"] for t in tours} - WORDS.keys():
            raise ValueError(f"activities with no words in source.py: {', '.join(sorted(new))}")
        con.execute("CREATE TABLE tours AS " + query("clean"), {"oldest": oldest})
        activities = rows(con, query("activities"))
        mistakes = con.execute("SELECT count(*) FROM raw WHERE min_age > $oldest", {"oldest": oldest}).fetchone()[0]
    for t in tours:
        t["on_topic"] = on_topic(t)
    return {"tours": tours, "activities": activities, "problems": problems, "age_mistakes": mistakes}
