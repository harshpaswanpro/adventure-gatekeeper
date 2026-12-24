import pytest

from gatekeeper.gate import ASK, CLOSED, OPEN, Person, Rules, answer, person

R = Rules(light_kg=80, adult=18, weight_matters=frozenset({"zipline"}))
ADULT = Person(30, 70)


def tour(**k):
    return {"activity": "zipline", "min_age": 5, "max_kg": 120, "expecting_ok": False, **k}


@pytest.mark.parametrize(
    ("change", "who", "want"),
    [
        ({}, Person(5, 18), (OPEN, [])),  # exactly the minimum age is allowed
        ({}, Person(4, 16), (CLOSED, ["age"])),
        ({}, Person(30, 120), (OPEN, [])),  # exactly the weight limit is allowed
        ({}, Person(30, 120.5), (CLOSED, ["weight"])),
        ({"min_age": None}, Person(17, 60), (ASK, ["age"])),
        ({"min_age": None}, Person(18, 60), (OPEN, [])),
        ({"max_kg": None}, Person(30, 80), (OPEN, [])),
        ({"max_kg": None}, Person(30, 81), (ASK, ["weight"])),
        ({"max_kg": None, "activity": "boat"}, Person(30, 110), (OPEN, [])),
        ({}, Person(30, 66, True), (CLOSED, ["expecting"])),
        ({"expecting_ok": None}, Person(30, 66, True), (ASK, ["expecting"])),
        ({"expecting_ok": True}, Person(30, 66, True), (OPEN, [])),
    ],
)
def test_one_person(change, who, want):
    assert answer(tour(**change), [who], R) == want


def test_one_firm_no_closes_the_gate_for_everyone():
    assert answer(tour(max_kg=None), [ADULT, Person(3, 14), Person(40, 100)], R) == (CLOSED, ["age"])


def test_a_missing_limit_is_never_read_as_safe():
    blank = tour(min_age=None, max_kg=None, expecting_ok=None)
    assert answer(blank, [Person(6, 20), Person(40, 115), Person(30, 60, True)], R) == (ASK, ["age", "expecting", "weight"])


@pytest.mark.parametrize("raw", [[30], [30, 70, "maybe"], [-1, 70], [30, 900], [30, 70, "expecting", 1]])
def test_bad_people_are_refused(raw):
    with pytest.raises(ValueError):
        person(raw)
