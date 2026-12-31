from copy import deepcopy
import pytest

if __package__:
    from .example import CASES, ADD, STOP, plan
    from .solution import revise, replay, handles
else:
    from example import CASES, ADD, STOP, plan
    from solution import revise, replay, handles


@pytest.mark.parametrize("name,text,number,reply,start,target", CASES)
def test_whole_plan(name, text, number, reply, start, target):
    before = deepcopy(start)
    if name == "C1":
        # Bare second item remains with the existing single-object guard.
        assert not handles(reply)
        return
    result = revise(start, reply)
    assert start == before
    assert result == target
    if "actions" in result:
        assert "order_id" not in result["actions"][-1]
        assert len(result["intents"]) == len(set(result["intents"]))


@pytest.mark.parametrize("reply", ["Track it instead.", "Track it too.", ADD])
def test_never_guess_between_two(reply):
    assert revise(plan("blue/R-2", "red/?"), reply) == STOP


@pytest.mark.parametrize("reply", [None, "Do not track the red kit too.",
                                    "Track the red kit too. Cancel the return.", "Track it"])
def test_unrecognised(reply):
    assert not handles(reply)
    assert revise(plan("blue/R-2"), reply) == {"error": "unbound_reply"}


def test_counts():
    rows = list(replay(CASES))
    assert [sum(bits[i] for _, bits, _ in rows) for i in range(3)] == [3, 8, 12]
    assert [key for key, bits, _ in rows if not bits[1]] == ["A1", "A2", "A3", "A4"]


def test_copy():
    current = plan("review", "blue/?")
    result = revise(current, "  TRACK THE RED KIT TOO! ")
    assert result == plan("review", "blue/?", "red/?")
    result["actions"][0]["evidence_ids"].append("X")
    assert current == plan("review", "blue/?")
