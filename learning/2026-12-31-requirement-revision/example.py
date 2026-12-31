"""Hand labels. Each row carries both turns, the initial plan and the target."""
def plan(*codes):
    actions = []
    labels = []
    for code in codes:
        if code == "review":
            row = dict(intent="return", decision="review", evidence_ids=[])
        else:
            color, value = code.split("/")
            row = dict(intent="track_replacement")
            if color != "_":
                row["item"] = color
            if value == "?":
                row.update(decision="ask", missing=["order_id"])
            else:
                row.update(decision="lookup", order_id=value)
        if row["intent"] not in labels:
            labels.append(row["intent"])
        actions.append(row)
    return dict(intents=labels, actions=actions)


BLUE = "Track the blue kit."
RED = "Track the red kit."
BOTH = "Return this. Track the blue kit."
ADD = "Track the red kit too."
SWITCH = "Track the red kit instead."
IT = "Track it instead."
STOP = {"error": "clarify_item"}
CASES = (
    ("A1", BLUE, "R-2", ADD, plan("blue/R-2"), plan("blue/R-2", "red/?")),
    ("A2", RED, "R-7", "Track the blue kit too.", plan("red/R-7"), plan("red/R-7", "blue/?")),
    ("A3", BLUE, "", ADD, plan("blue/?"), plan("blue/?", "red/?")),
    ("A4", BOTH, "R-2", ADD, plan("review", "blue/R-2"), plan("review", "blue/R-2", "red/?")),
    ("S1", BLUE, "R-2", SWITCH, plan("blue/R-2"), plan("red/?")),
    ("S2", BOTH, "R-2", SWITCH, plan("review", "blue/R-2"), plan("review", "red/?")),
    ("P1", BLUE, "R-2", IT, plan("blue/R-2"), STOP),
    ("P2", RED, "", "Track it too.", plan("red/?"), STOP),
    ("C1", BLUE, "R-2", RED, plan("blue/R-2"), STOP),
    ("C2", RED, "R-7", ADD, plan("red/R-7"), STOP),
    ("C3", "Track my replacement.", "R-2", ADD, plan("_/R-2"), STOP),
    ("C4", "Return this.", "", ADD, plan("review"), STOP),
)
