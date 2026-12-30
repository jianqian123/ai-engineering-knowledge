"""Hand-labelled final actions and the clause to inspect, independent of routing."""
# case, ticket, first tracking number, next turn, decision, object, turn, clause
CASES = (
    ("N1", "Do not return this. Track my replacement.", "", None, "ask", "", 1, 1),
    ("N2", "Track the replacement. Don’t return the blue kit.", "", None, "ask", "", 1, 2),
    ("R1", "Cancel the return. Actually, return the blue kit.", "", None, "review", "blue", 1, 2),
    ("R2", "Do not return the red kit.", "", "Return the red kit.", "review", "red", 2, 1),
    ("F1", "Track the blue kit.", "", "My order is R-2.", "lookup", "blue", 2, 1),
    ("F2", "Find the red kit.", "", "My order is R-2", "lookup", "red", 2, 1),
    ("S1", "Track the blue kit.", "R-2", "Track the red kit instead.", "ask", "red", 2, 1),
    ("S2", "Find the red kit.", "R-2", "Find the blue kit instead.", "ask", "blue", 2, 1),
)


def expected(decision, item):
    if decision == "review":
        action = dict(intent="return", decision="review", evidence_ids=[])
    elif decision == "ask":
        action = dict(intent="track_replacement", decision="ask", missing=["order_id"])
    elif decision == "lookup":
        action = dict(intent="track_replacement", decision="lookup", order_id="R-2")
    else:
        raise ValueError(decision)
    if item:
        action["item"] = item
    return dict(intents=[action["intent"]], actions=[action])
