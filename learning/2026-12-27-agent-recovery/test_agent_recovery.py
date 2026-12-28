import pytest
if __package__:
    from .solution import Event, Trace, cases, decide, evaluate, scan
else:
    from solution import Event, Trace, cases, decide, evaluate, scan


@pytest.mark.parametrize("mode,lost,stale", [
    ("tail", {"T2", "A1", "P1", "L1", "L2"}, {"L3"}),
    ("full", {"L1", "L2"}, {"L3"}),
    ("refresh", set(), {"L3"}),
    ("version", set(), set()),
])
def test_outcomes(mode, lost, stale):
    rows = list(evaluate(mode))
    assert len({r[0] for r in rows}) == len(rows) == 16
    assert {r[0] for r in rows if r[2]} == lost
    assert {r[0] for r in rows if r[4]} == stale
    for case, (name, action, dropped, grants, _) in zip(cases(), rows):
        assert grants == case.allowed
        assert dropped == (case.missing if name in lost else ())
        if not case.missing:
            assert action == ("retry" if mode == "version" and name == "L3" else "replace")


def test_labels():
    for c in cases():
        keys, _ = scan(c.before + c.arrival)
        assert tuple(sorted(k + ":" + ref for s, k, ref in keys if s == "S")) == c.missing


def test_reject_then_resume():
    for c in cases():
        if c.name in {"A1", "A2", "P1", "P2", "L2"}:
            ref = c.missing[0].split(":")[1]
            updated = c.before + c.arrival + (Event("S", "no", ref),)
            assert decide(Trace("resume", updated, (), (), ()), "version") == "replace"
            assert ("S", ref) not in scan(updated)[1]


def test_one_reply_is_not_enough():
    events = (Event("S", "ask", "A"), Event("S", "ask", "B"), Event("S", "no", "A"))
    assert scan(events) == ({("S", "ask", "B")}, set())


def test_scopes():
    events = [Event("S", "ask", "A"), Event("X", "yes", "A"),
              Event("S", "call", "A"), Event("S", "result", "A")]
    assert scan(events) == ({("S", "ask", "A")}, set())


def test_orphan_approval():
    assert scan([Event("S", "yes", "A")]) == (set(), set())


@pytest.mark.parametrize("kinds", [("ask", "ask"), ("ask", "no", "yes"),
                                    ("call", "result", "result"), ("bad",)])
def test_invalid(kinds):
    with pytest.raises(ValueError):
        scan([Event("S", k, "A") for k in kinds])


def test_force_only_bypasses_size():
    case = Trace("short", (Event("S", "ask", "A"),), (), (), ())
    assert decide(case, "version", False) == "skip"
    assert decide(case, "version", True) == "wait"


def test_retry_fresh_snapshot():
    c = next(t for t in cases() if t.name == "L3")
    assert decide(c, "version") == "retry"
    assert decide(Trace("fresh", c.before + c.arrival, (), (), ("A",)), "version") == "replace"
