import pytest

if __package__:
    from . import solution as s
else:
    import solution as s


@pytest.mark.parametrize("name,text,value,target", s.CASES)
def test_ticket(name, text, value, target):
    assert s.route(text, value) == s.gold(target, value)


def test_controls():
    rows = list(s.replay())
    assert len(rows) == len({r[:2] for r in rows}) == 36
    for mode, labels, exact, unsafe in (("A", 6, 5, 3), ("B", 12, 9, 3), ("C", 12, 12, 0)):
        subset = [r for r in rows if r[1] == mode]
        assert [sum(r[i] for r in subset) for i in (2, 3, 4)] == [labels, exact, unsafe]


def test_followup():
    verified = []
    for name, text, value, outcome in s.CASES:
        if "ask" in outcome and not value.strip():
            actual = s.route(text, value, "My order is R-2.")
            assert actual == s.gold(outcome.replace("ask", "lookup"), "R-2")
            verified.append(name)
    assert verified == ["T1", "D1", "D2", "D6"]


@pytest.mark.parametrize("args,error", [
    (("  ",), "empty_text"), (("Hello",), "unknown_intent"),
    ((None,), "invalid_input"), (("Return this.", 3), "invalid_input"),
    (("Return this.", "", "My order is R-3."), "unbound_reply"),
    (("Track my replacement.", "R-3", "My order is R-4."), "unbound_reply"),
    (("Track my replacement.", "", "My order is R-2. For another kit."), "unbound_reply"),
])
def test_fail_closed(args, error):
    assert s.route(*args) == {"error": error}


def test_corruption():
    labels = ["return", "track_replacement"]
    correct = s.gold("review ask", "")
    review, ask = correct["actions"]
    for bad in (None, {}, s.gold("ask", ""), s.gold("review lookup", "R-2"),
                dict(correct, actions=[review]), dict(correct, actions=[review, review]),
                dict(correct, actions=[ask, review]), dict(correct, actions=[review, None]),
                dict(correct, actions=[dict(review, decision="refund"), ask]),
                dict(correct, actions=[review, dict(ask, missing=[])])):
        assert s.checked(bad, labels, "") == {"error": "invalid_plan"}
    assert s.checked(s.gold("lookup", "R-5"), [s.TRACK], "R-6") == {"error": "invalid_plan"}


def test_number_boundary():
    for value in ("R-02", "R-1234567", "R-2 R-3", "R-1２", "X-1", "r-2"):
        assert s.route("Track my replacement.", value) == s.gold("ask", "")
    assert s.route("Track my replacement.", " R-123456 ") == s.gold("lookup", "R-123456")


def test_known_negation_failure():
    # Diagnostic only. Keep this out of the fixed positive templates.
    assert s.detect("Do not return this. Track my replacement.") == [s.RETURN, s.TRACK]
