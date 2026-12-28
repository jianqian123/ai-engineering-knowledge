import pytest
if __package__:
    from . import solution as s
else:
    import solution as s


def failure(field="order_id", tool="lookup"):
    return s.Call("Track it.", "", "MISSING", field, tool)


@pytest.mark.parametrize("mode,expected", [
    ("args", set()),
    ("fields", {"L1", "L2", "L3", "L4"}),
    ("digits", {"L1", "L2", "L3", "L4", "H1", "H2", "H3", "H4"}),
])
def test_alerts(mode, expected):
    rows = list(s.replay())
    assert len(rows) == len({(name, t) for name, t, _, _ in rows}) == 36
    alerts = [(name, t) for name, t, _, cells in rows if cells[s.MODES.index(mode)][1]]
    assert sorted(alerts) == sorted((name, 3) for name in expected)


def test_correction_before_result():
    allowed = 0
    for name, calls in s.examples():
        if name.startswith("C"):
            m = s.Monitor("fields")
            assert [m.observe(name, [x]) for x in calls[:2]] == [(1, False), (2, False)]
            assert s.before_lookup(calls[2].number, False, "required") == "query"
            assert m.observe(name, calls[2:]) == (0, False)
            allowed += 1
    assert allowed == 4


def test_after_warning():
    pairs = list(s.followups())
    assert len(pairs) == 8
    assert {name for name, *_ in pairs} == {"L1", "L2", "L3", "L4"}
    assert sum(bool(v) for _, v, *_ in pairs) == 4
    for _, value, warned, sticky, required in pairs:
        assert warned and sticky == "hold"
        assert required == ("query" if value else "ask")


def test_parallel():
    m = s.Monitor("fields")
    assert m.observe("S", [failure()] * 3) == (1, False)
    assert m.observe("S", [failure(), failure("zip")]) == (0, False)
    assert m.observe("S", [failure(), s.Call("Check.", "R", "OK")]) == (0, False)


def test_field_change():
    m = s.Monitor("fields")
    assert [m.observe("S", [failure(k)])[0] for k in ("zip", "zip", "order_id")] == [1, 2, 1]


def test_independent_streams():
    m = s.Monitor("fields")
    assert [m.observe(a, [failure(tool=b)])[0] for a, b in
            (("S", "X"), ("T", "X"), ("S", "Y"), ("S", "X"))] == [1, 1, 1, 2]


def test_refusal_is_not_an_error():
    m = s.Monitor("fields")
    for _ in range(3):
        m.observe("S", [failure()])
    assert m.observe("S", [s.Call("No.", "", "DENIED")]) == (3, False)
    assert m.observe("S", [failure()]) == (4, True)


def test_success_resets():
    m = s.Monitor("fields")
    seq = [failure(), failure(), s.Call("Check.", "R", "OK"), failure()]
    assert [m.observe("S", [c])[0] for c in seq] == [1, 2, 0, 1]


@pytest.mark.parametrize("batch", [[], [failure(), failure(tool="other")]])
def test_bad_group(batch):
    with pytest.raises(ValueError):
        s.Monitor("fields").observe("S", batch)


def test_presence_is_not_validation():
    assert s.before_lookup("  ", False, "required") == "ask"
    assert s.before_lookup("?", True, "required") == "query"


def test_counterexample_same_field_different_requests():
    m = s.Monitor("fields")
    calls = [s.Call("Track " + item, "", "MISSING", "order_id") for item in ("A", "B", "C")]
    assert [m.observe("S", [x])[1] for x in calls] == [False, False, True]

