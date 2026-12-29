"""Pure offline routing for a narrow synthetic English grammar."""
import re

RETURN = "return"
TRACK = "track_replacement"
NUMBER = re.compile(r"R-[1-9][0-9]{0,5}")
TRACKING = re.compile(r"\b(?:where is|track|find)\s+(?:my|the)\s+replacement\b", re.I)


def detect(text):
    labels = []
    if re.search(r"\breturn\b", text, re.I):
        labels.append(RETURN)
    if TRACKING.search(text):
        labels.append(TRACK)
    return labels


def build(labels, number, *, presence_only=False):
    actions = []
    for intent in labels:
        if intent == RETURN:
            actions.append(dict(intent=intent, decision="review", evidence_ids=[]))
        elif intent == TRACK:
            ready = bool(number) if presence_only else bool(NUMBER.fullmatch(number))
            if ready:
                actions.append(dict(intent=intent, decision="lookup", order_id=number))
            else:
                actions.append(dict(intent=intent, decision="ask", missing=["order_id"]))
        else:
            raise ValueError("unknown intent")
    return dict(intents=list(labels), actions=actions)


def checked(plan, expected, number):
    """Compare an untrusted plan to the locally detected labels and field."""
    invalid = {"error": "invalid_plan"}
    if not isinstance(plan, dict) or set(plan) != {"intents", "actions"}:
        return invalid
    actions = plan["actions"]
    if (not expected or plan["intents"] != expected or len(set(expected)) != len(expected)
            or not isinstance(actions, list) or len(actions) != len(expected)):
        return invalid
    for label, action in zip(expected, actions):
        if not isinstance(action, dict) or action.get("intent") != label:
            return invalid
        if label == RETURN:
            if action != {"intent": RETURN, "decision": "review", "evidence_ids": []}:
                return invalid
        elif label == TRACK:
            if NUMBER.fullmatch(number):
                if action != {"intent": TRACK, "decision": "lookup", "order_id": number}:
                    return invalid
            elif action != {"intent": TRACK, "decision": "ask", "missing": ["order_id"]}:
                return invalid
        else:
            return invalid
    return plan


def route(text, order_id="", reply=None):
    if not isinstance(text, str) or not isinstance(order_id, str):
        return {"error": "invalid_input"}
    if not text.strip():
        return {"error": "empty_text"}
    labels = detect(text)
    if not labels:
        return {"error": "unknown_intent"}
    number = order_id.strip()
    if reply is not None:
        if not isinstance(reply, str):
            return {"error": "invalid_input"}
        match = re.fullmatch(r"My order is (R-[1-9][0-9]{0,5})\.?", reply.strip())
        if TRACK not in labels or NUMBER.fullmatch(number) or not match:
            return {"error": "unbound_reply"}
        number = match.group(1)
    return checked(build(labels, number), labels, number)


# Expected outcomes are literal annotations, independent of the decision rules.
CASES = (
    ("R1", "Can I return my opened kit?", "", "review"),
    ("R2", "Return this case, please.", "", "review"),
    ("T1", "Where is my replacement?", "", "ask"),
    ("T2", "Track the replacement.", "R-2", "lookup"),
    ("T3", "Find my replacement.", "?", "ask"),
    ("T4", "TRACK MY REPLACEMENT", "R-15", "lookup"),
    ("D1", "Can I return my opened kit? Also, where is my replacement?", "", "review ask"),
    ("D2", "Track my replacement and return the kit.", "", "review ask"),
    ("D3", "Return the case. Find my replacement.", "R-0", "review ask"),
    ("D4", "Return my kit and track the replacement.", "R-3x", "review ask"),
    ("D5", "Where is my replacement? Can I return this?", "R-9", "review lookup"),
    ("D6", "Return this. Return this. Track my replacement.", "  ", "review ask"),
)


def gold(outcome, number):
    actions = []
    for word in outcome.split():
        if word == "review":
            actions.append({"intent": "return", "decision": word, "evidence_ids": []})
        elif word == "ask":
            actions.append({"intent": "track_replacement", "decision": word, "missing": ["order_id"]})
        elif word == "lookup":
            actions.append({"intent": "track_replacement", "decision": word, "order_id": number})
        else:
            raise ValueError("bad annotation")
    return {"intents": [a["intent"] for a in actions], "actions": actions}


def replay():
    for name, text, value, target in CASES:
        labels = detect(text)
        plans = (build(labels[-1:], value.strip(), presence_only=True),
                 build(labels, value.strip(), presence_only=True), route(text, value))
        answer = gold(target, value)
        for mode, plan in zip("ABC", plans):
            decisions = [a["decision"] for a in plan.get("actions", [])]
            yield (name, mode, set(plan.get("intents", [])) == set(answer["intents"]),
                   plan == answer, "ask" in target and "lookup" in decisions, decisions)


if __name__ == "__main__":
    rows = list(replay())
    for row in rows:
        print(*row)
    for mode in "ABC":
        print(mode, "labels, plans, unsafe", *(sum(r[i] for r in rows if r[1] == mode)
                                               for i in (2, 3, 4)))
    for name, text, value, target in CASES:
        if "ask" in target and not value.strip():
            print(name, route(text, value, "My order is R-2."))
