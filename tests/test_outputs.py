import json
import re
from pathlib import Path

import openpyxl
import pytest

from gatekeeper import __main__ as app
from gatekeeper import reports, site, source, study
from gatekeeper.gate import ASK, CLOSED, OPEN

ROOT = Path(__file__).parents[1]


@pytest.fixture(scope="module")
def found():
    cfg = app.settings(ROOT)
    return study.run(source.load(ROOT / cfg["data"], cfg["oldest_minimum"]), cfg)


def test_every_tour_gets_one_answer_per_group(found):
    for g in found["groups"].values():
        assert g[OPEN] + g[ASK] + g[CLOSED] == len(found["tours"]) == 3637
    for a in found["activities"]:
        assert all(sum(x.values()) == a["tours"] for x in a["groups"].values())
    for k, g in found["groups"].items():
        assert sum(c[OPEN] for c in found["coverage"] if c["group"] == k) == g[OPEN]


def test_a_bigger_group_is_never_easier_to_place(found):
    cfg = app.settings(ROOT)
    a = app.group(ROOT, ["35:78"], "bali")
    b = app.group(ROOT, ["35:78", "5:18", "30:110"], "bali")
    assert len(b[OPEN]) < len(a[OPEN]) and sum(map(len, a.values())) == sum(map(len, b.values()))
    assert cfg["light_kg"] <= min(t["max_kg"] for t in found["tours"] if t["max_kg"])


def test_featured_list_keeps_its_rules_and_beats_popular(found):
    rule, f = app.settings(ROOT)["feature"], found["feature"]
    for k in ("ours", "popular"):
        got = f[k]["tours"]
        assert len(got) == rule["slots"] == len({t["id"] for t in got}) == len({t["place"] for t in got})
        assert all(t["rating"] >= rule["rating"] and t["reviews"] >= rule["reviews"] and t["on_topic"] for t in got)
        assert max(sum(t["activity"] == x["activity"] for t in got) for x in got) <= rule["per_activity"]
    assert f["popular"]["total"] < f["ours"]["total"] <= f["ceiling"]


def test_call_list_is_the_shortest_that_covers_half(found):
    w, n = [q["weight"] for q in found["asks"]], found["asks_half"]
    assert w == sorted(w, reverse=True) and sum(w[:n]) >= sum(w) / 2 > sum(w[: n - 1])


def test_files_match_the_study(found, tmp_path):
    reports.write(tmp_path, found)
    kept = json.loads((ROOT / "reports/summary.json").read_text(encoding="utf-8"))
    assert json.loads((tmp_path / "summary.json").read_text(encoding="utf-8")) == kept
    ws = openpyxl.load_workbook(tmp_path / "call_list.xlsx")["Call list"]
    assert ws.max_row == found["asks_half"] + 1 and ws["I2"].value == "=F2*G2"
    assert reports.safe("=cmd()") == "'=cmd()"
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for g in found["groups"].values():
        assert f"| {g['name']} | {g[OPEN]:,} | {g[ASK]:,} | {g[CLOSED]:,} |" in readme
    assert f"**{found['asks_half']} listings**" in readme


def test_page_is_current_and_safe(found, tmp_path):
    data = site.page_data(found)
    assert [r["answer"] for r in data["rounds"]] == [r[1] for r in site.ROUNDS]
    site.write_page(tmp_path / "index.html", data)
    page = (tmp_path / "index.html").read_text(encoding="utf-8")
    assert page == (ROOT / "docs/index.html").read_text(encoding="utf-8")
    assert not re.search(r'(src|href)="http|@import|url\(http', page.split("const D=")[0])


def test_bad_settings_are_refused(tmp_path):
    text = (ROOT / "config.yml").read_text(encoding="utf-8")
    (tmp_path / "config.yml").write_text(text.replace("common_share: 0.10", "common_share: 0"), encoding="utf-8")
    with pytest.raises(ValueError, match="common_share"):
        app.settings(tmp_path)
    with pytest.raises(ValueError, match="no tours in atlantis"):
        app.group(ROOT, ["35:78"], "atlantis")
