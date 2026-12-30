"""Replay at most two synthetic turns. No storage or service calls."""
import re

TRACK = "track_replacement"
NUMBER = r"R-[1-9][0-9]{0,5}"
ITEM = r"(?:(blue|red) kit|replacement)"
RET = r"(?:can i )?return (?:this|(?:my|the|this) (?:(blue|red) kit|opened kit|kit|case))"


def parse(clause):
    s = clause.lower().replace("’", "'")
    s = re.sub(r"^(?:actually|also),? +", "", s).removesuffix(", please")
    if s == "cancel the return":
        return "return", "", "cancel"
    negative = re.match(r"(?:do not|don't) +", s)
    if negative:
        s = s[negative.end():]
    change = "cancel" if negative else "request"
    m = re.fullmatch(RET, s)
    if m:
        return "return", m[1] or "", change
    m = re.fullmatch(r"(?:track|find|where is) (?:my|the) " + ITEM + r"( instead)?", s)
    if m and not (negative and m[2]):
        return TRACK, m[1] or "", "switch" if m[2] else change
    return None


def route(text, order_id="", reply=None, *, trace=None):
    if not isinstance(text, str) or not isinstance(order_id, str) or (
            reply is not None and not isinstance(reply, str)):
        return {"error": "invalid_input"}
    if not text.strip():
        return {"error": "empty_text"}
    # One active object per intent. An unqualified object is a separate slot.
    active = {}
    number = ""
    first_track = True
    events = []
    for turn, message in enumerate([text] if reply is None else [text, reply], 1):
        failure = {"error": "unbound_reply" if turn == 2 else "unknown_intent"}
        clauses = [c.strip() for c in re.split(r"[.?!]+|\s+and\s+", message.strip(),
                                                flags=re.I) if c.strip()]
        if not clauses:
            return failure
        for index, clause in enumerate(clauses, 1):
            fill = re.fullmatch("My order is (" + NUMBER + ")", clause)
            if fill:
                if (turn != 2 or len(clauses) != 1 or TRACK not in active or number
                        or message.strip() not in (clause, clause + ".")):
                    return {"error": "unbound_reply"}
                intent, item, change = TRACK, active[TRACK], "fill"
                number = fill[1]
            else:
                event = parse(clause)
                if event is None:
                    return failure
                intent, item, change = event
            previous = active.get(intent)
            if change == "cancel":
                if previous is not None and previous != item:
                    return {"error": "clarify_item"}
                active.pop(intent, None)
                if intent == TRACK:
                    number = ""
            elif change == "switch":
                if not item or not previous or previous == item:
                    return {"error": "clarify_item"}
                active[intent] = item
                number = ""
            elif change == "request":
                if previous is not None and previous != item:
                    return {"error": "clarify_item"}
                active[intent] = item
                if intent == TRACK and turn == 1 and first_track:
                    value = order_id.strip()
                    number = value if re.fullmatch(NUMBER, value) else ""
            if intent == TRACK:
                first_track = False
            events.append(dict(turn=turn, clause=index, text=clause, intent=intent,
                               item=item, before=previous, change=change,
                               after=active.get(intent), order_id=number if intent == TRACK else ""))
    actions = []
    for intent in ("return", TRACK):
        if intent not in active:
            continue
        action = {"intent": intent}
        if active[intent]:
            action["item"] = active[intent]
        if intent == "return":
            action.update(decision="review", evidence_ids=[])
        elif number:
            action.update(decision="lookup", order_id=number)
        else:
            action.update(decision="ask", missing=["order_id"])
        actions.append(action)
    if trace is not None:
        trace.extend(events)
    return dict(intents=[a["intent"] for a in actions], actions=actions)


def control(text, value, reply):
    """Decision-only keyword comparison. No representation of named items."""
    words = re.findall("[a-z]+", text.lower())
    wants_return = "return" in words
    wants_track = any(phrase in text.lower() for phrase in (
        "track my replacement", "track the replacement", "find my replacement",
        "find the replacement", "where is my replacement", "where is the replacement"))
    if not (wants_return or wants_track):
        return "unknown_intent"
    ready = bool(re.fullmatch(NUMBER, value.strip()))
    if reply is not None:
        if not wants_track or ready or not re.fullmatch("My order is " + NUMBER + r"\.?", reply.strip()):
            return "unbound_reply"
        ready = True
    result = ["review"] if wants_return else []
    if wants_track:
        result.append("lookup" if ready else "ask")
    return " ".join(result)


def compare(cases, expected):
    for name, text, value, reply, decision, item, turn, index in cases:
        events = []
        plan = route(text, value, reply, trace=events)
        event = next((e for e in events if (e["turn"], e["clause"]) == (turn, index)), {})
        yield name, control(text, value, reply), plan == expected(decision, item), event, plan


if __name__ == "__main__":
    from example import CASES, expected
    for row in compare(CASES, expected):
        print(*row)
