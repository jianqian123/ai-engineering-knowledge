"""Pure second-turn planner for a validated first-turn plan, never a tool call."""
from copy import deepcopy
import re

TRACK = "track_replacement"
FOLLOW = re.compile(r"track (?:the (red|blue) kit|it) (too|instead)[.?!]?", re.I | re.ASCII)


def handles(reply):
    return isinstance(reply, str) and FOLLOW.fullmatch(reply.strip()) is not None


def revise(current, reply, *, overwrite=False):
    """Return no partial actions on ambiguity. Input is trusted router output."""
    if not handles(reply):
        return {"error": "unbound_reply"}
    color, cue = FOLLOW.fullmatch(reply.strip().lower()).groups()
    rows = current.get("actions", [])
    tracks = [a for a in rows if a["intent"] == TRACK]
    if not color or len(tracks) != 1 or tracks[0].get("item") not in {"red", "blue"}:
        return {"error": "clarify_item"}
    if color == tracks[0]["item"]:
        return {"error": "clarify_item"}
    result = deepcopy(current)
    if cue == "instead" or overwrite:
        result["actions"] = [a for a in result["actions"] if a["intent"] != TRACK]
    result["actions"].append(dict(intent=TRACK, item=color, decision="ask",
                                  missing=["order_id"]))
    return result


def single(current, reply):
    """Narrow control for the labelled inputs only. One object, no too or it."""
    match = re.fullmatch(r"Track the (red|blue) kit( instead)?[.]", reply)
    if not match:
        return {"error": "unbound_reply"}
    if not match[2]:
        return {"error": "clarify_item"}
    other = [a for a in current["actions"] if a["intent"] != TRACK]
    return dict(intents=current["intents"], actions=other + [
        dict(intent=TRACK, item=match[1], decision="ask", missing=["order_id"])])


def replay(cases):
    for name, _, _, reply, start, expected in cases:
        old = single(start, reply)
        # Unmatched input stays on the previous route in both new arms.
        results = (old, revise(start, reply, overwrite=True), revise(start, reply)) if (
            handles(reply)) else (old, old, old)
        yield name, tuple(r == expected for r in results), results


if __name__ == "__main__":
    from example import CASES
    rows = list(replay(CASES))
    for name, hits, outputs in rows:
        print(name, hits, outputs[-1])
    print("exact", [sum(hits[i] for _, hits, _ in rows) for i in range(3)])
