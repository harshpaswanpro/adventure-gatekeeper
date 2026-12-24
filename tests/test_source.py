import csv

import pytest

from gatekeeper import source

ROW = {
    "id": "a1",
    "title": "Quad  tour",
    "destination": "bali",
    "activity_type": "atv",
    "weight_limit_kg": "100",
    "weight_limit_lbs": "220",
    "min_age": "6",
    "driver_min_age": "",
    "pregnancy_ok": "False",
    "rating": "4.5",
    "reviews": "10",
    "canonical_url": "",
}


def write(path, *changes):
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(ROW))
        w.writeheader()
        for i, c in enumerate(changes):
            w.writerow({**ROW, "id": f"a{i}", **c})
    return path


def test_tidies_without_filling_blanks(tmp_path):
    got = source.load(write(tmp_path / "t.csv", {}, {"min_age": "0", "weight_limit_kg": "", "weight_limit_lbs": "", "pregnancy_ok": ""}, {"min_age": "70"}), 60)
    a, b, c = sorted(got["tours"], key=lambda t: t["id"])
    assert (a["title"], a["min_age"], a["max_kg"], a["expecting_ok"]) == ("Quad tour", 6, 100, False)
    assert (b["min_age"], b["max_kg"], b["expecting_ok"]) == (None, None, None)
    assert c["min_age"] is None and got["age_mistakes"] == 1


@pytest.mark.parametrize(
    "change", [{"id": "a0"}, {"title": " "}, {"rating": "9"}, {"rating": ""}, {"min_age": "-1"}, {"weight_limit_kg": "0", "weight_limit_lbs": "0"}, {"weight_limit_lbs": "300"}]
)
def test_broken_files_stop_the_run(tmp_path, change):
    with pytest.raises(ValueError, match="failed its checks"):
        source.load(write(tmp_path / "t.csv", {}, change), 60)


def test_empty_missing_and_unknown(tmp_path):
    with pytest.raises(ValueError, match="empty"):
        source.load(write(tmp_path / "t.csv"), 60)
    with pytest.raises(FileNotFoundError):
        source.load(tmp_path / "none.csv", 60)
    with pytest.raises(ValueError, match="hang-gliding"):
        source.load(write(tmp_path / "u.csv", {"activity_type": "hang-gliding"}), 60)


def test_title_check():
    assert source.on_topic({"title": "Sunset HORSE ride", "activity": "horseback"})
    assert not source.on_topic({"title": "Bars Unknown: Vegas Strip Speakeasies, Dives & Gems".replace("Dives", "Bars"), "activity": "scuba"})
