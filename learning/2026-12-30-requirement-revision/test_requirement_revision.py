import pytest

if __package__:
    from .example import CASES, expected
    from .solution import compare, route
else:
    from example import CASES, expected
    from solution import compare, route


@pytest.mark.parametrize("name,text,value,reply,decision,item,turn,index", CASES)
def test_ticket(name, text, value, reply, decision, item, turn, index):
    events = []
    assert route(text, value, reply, trace=events) == expected(decision, item)
    focus, = [e for e in events if (e["turn"], e["clause"]) == (turn, index)]
    assert focus["item"] == {"N1": "", "N2": "blue"}.get(name, item)
    assert focus["change"] == dict(N="cancel", R="request", F="fill", S="switch")[name[0]]
    if name.startswith("S"):
        assert events[0]["order_id"] == "R-2"
        assert focus["before"] != item and focus["after"] == item and not focus["order_id"]


def test_report():
    rows = list(compare(CASES, expected))
    assert [r[1] for r in rows] == ["review ask"] * 2 + ["review", "unbound_reply"] + [
        "unknown_intent"] * 4
    assert len(rows) == 8 and all(r[2] and r[3] for r in rows)


@pytest.mark.parametrize("args,error", [
    ((None,), "invalid_input"), ((" ",), "empty_text"),
    (("Track the blue kit. Track the red kit.",), "clarify_item"),
    (("Return the blue kit.", "", "Cancel the return."), "clarify_item"),
    (("Track the blue kit.", "", "My order is R-02."), "unbound_reply"),
    (("Track the blue kit.", "R-8", "My order is R-9."), "unbound_reply"),
    (("Track the blue kit.", "", "My order is R-2. New kit."), "unbound_reply"),
    (("Do not track the blue kit.", "", "My order is R-9."), "unbound_reply"),
    (("Track the red kit instead.",), "clarify_item"),
    (("Return this. Maybe later.",), "unknown_intent"),
])
def test_stop(args, error):
    events = []
    assert route(*args, trace=events) == {"error": error}
    assert not events


def test_cancel_by_itself():
    assert route("Do not return this.") == {"intents": [], "actions": []}


def test_only_return_survives():
    assert route("Return the red kit. Track the blue kit.", "R-7",
                 "Don't track the blue kit.") == expected("review", "red")


def test_reactivation_does_not_restore_number():
    assert route("Track the blue kit.", "R-2",
                 "Do not track the blue kit. Track the blue kit.") == expected("ask", "blue")


def test_unrelated_number():
    assert route("Return this.", "R-2", "Track the blue kit.")["actions"][-1] == (
        expected("ask", "blue")["actions"][0])


def test_other_intent_survives_switch():
    result = route("Return the blue kit. Track the blue kit.", "R-2",
                   "Track the red kit instead.")
    assert result["actions"] == expected("review", "blue")["actions"] + expected("ask", "red")["actions"]


def test_revoke_live_return_and_keep_tracking():
    events = []
    result = route("Return the blue kit. Track the red kit.", "R-2",
                   "Do not return the blue kit.", trace=events)
    assert result == expected("lookup", "red")
    assert events[-1]["before"] == "blue" and events[-1]["after"] is None


def test_reopen_after_live_cancellation():
    result = route("Return the blue kit.", "",
                   "Don't return the blue kit. Actually, return the blue kit.")
    assert result == expected("review", "blue")
