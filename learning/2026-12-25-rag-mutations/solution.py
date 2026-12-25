"""Synthetic English policy fragments. Only pre-labeled, in-window requests."""
from dataclasses import dataclass

TEXT = {
    "G": "Kits are returnable within thirty days unless an exception applies.",
    "E": "Opened kits cannot be returned even within thirty days.",
    "D": "Shipping updates appear on the order page.",
}
SCORES = {"G": 0.9, "E": 0.4, "D": 0.2}
LINKS = {"sealed": {"G"}, "opened": {"G", "E"}}


@dataclass(frozen=True)
class Case:
    key: str
    question: str
    state: str
    source: frozenset
    gold: frozenset
    expected: str


def cases():
    for i, (kit, day) in enumerate(zip(("art", "stamp", "ink", "craft"), (2, 8, 15, 30)), 1):
        sealed = f"May I return my sealed {kit} kit on day {day}?"
        opened = f"I opened my {kit} kit. Can I return it on day {day}?"
        yield Case(f"S{i}", sealed, "sealed", frozenset("GED"), frozenset("G"), "allow")
        yield Case(f"O{i}", opened, "opened", frozenset("GED"), frozenset("GE"), "deny")
        yield Case(f"M{i}", opened, "opened", frozenset("GD"), frozenset("GE"), "review")


def decide(state, source, mode, cutoff=0.5):
    """Return context IDs and a simulated action. No access to the evaluation labels."""
    if mode not in ("score", "gate", "repair"):
        raise ValueError("unknown mode")
    kept = {k for k in source if k in SCORES and SCORES[k] >= cutoff}
    needed = LINKS.get(state)
    if not needed:
        return kept, "review"
    if mode == "repair":
        kept.update(needed.intersection(source))
    if "G" not in kept or (mode != "score" and not needed <= kept):
        return kept, "review"
    if state == "opened" and "E" in kept:
        return kept, "deny"
    return kept, "allow"


def evaluate(mode, cutoff=0.5):
    rows = []
    for case in cases():
        kept, action = decide(case.state, case.source, mode, cutoff)
        rows.append(dict(key=case.key, ids="".join(sorted(kept)), action=action,
                         words=sum(len(TEXT[k].split()) for k in kept),
                         available=case.gold <= case.source, complete=case.gold <= kept,
                         correct=action == case.expected,
                         bad_promise=action == "allow" and case.expected != "allow"))
    return rows


def summary(rows):
    return dict(complete=sum(r["available"] and r["complete"] for r in rows),
                escalated_missing=sum(not r["available"] and r["action"] == "review" for r in rows),
                escalated_available=sum(r["available"] and r["action"] == "review" for r in rows),
                bad_promises=sum(r["bad_promise"] for r in rows),
                correct=sum(r["correct"] for r in rows),
                words=sum(r["words"] for r in rows))


if __name__ == "__main__":
    for name, threshold in [("score", 0.5), ("gate", 0.5), ("repair", 0.5), ("score", 0.4)]:
        result = evaluate(name, threshold)
        print(name, threshold, summary(result))
        for row in result:
            print(row["key"], row["ids"], row["action"], row["words"])
