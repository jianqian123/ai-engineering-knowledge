"""Replay synthetic read-only lookups. No service or model calls."""
from dataclasses import dataclass
import re

MODES = ("args", "fields", "digits")
QUERIES = (
    ("Find my replacement.", "Track the replacement.", "Where is the new parcel?"),
    ("Check delivery.", "Show shipping.", "When will it arrive?"),
    ("Locate the exchange.", "Track my exchange.", "Is the swap in transit?"),
    ("Find my parcel.", "Show my parcel.", "Check the package."),
)


@dataclass(frozen=True)
class Call:
    query: str
    number: str
    code: str
    field: str = ""
    tool: str = "lookup"

    @property
    def message(self):
        if self.code == "MISSING":
            return f"{self.field} required"
        return f"HTTP {self.code}"


def examples():
    for group in "LCH":
        for i, queries in enumerate(QUERIES, 1):
            ref = f"R-{i}"
            missing = [Call(q, "", "MISSING", "order_id") for q in queries]
            if group == "L":
                calls = missing
            elif group == "C":
                calls = missing[:2] + [Call(queries[2], ref, "OK")]
            else:
                calls = [Call(queries[0], ref, code) for code in ("401", "404", "401")]
            yield group + str(i), calls


def signature(call, mode):
    if mode == "args":
        return call.query, call.number, call.code
    if mode == "fields":
        return call.code, call.field
    if mode == "digits":
        return re.sub(r"[0-9]+", "", call.message)
    raise ValueError("unknown mode")


class Monitor:
    """One observation per session, tool and ordered round, after grouping."""
    def __init__(self, mode):
        if mode not in MODES:
            raise ValueError("unknown mode")
        self.mode = mode
        self.state = {}

    def observe(self, session, batch):
        calls = tuple(batch)
        if not session or len({c.tool for c in calls}) != 1:
            raise ValueError("expected one session and one tool")
        slot = (session, calls[0].tool)
        keys = {signature(c, self.mode) for c in calls if c.code != "DENIED"}
        if any(c.code == "OK" for c in calls) or len(keys) > 1:
            self.state.pop(slot, None)
            return 0, False
        old_key, count = self.state.get(slot, (None, 0))
        if not keys:
            return count, False
        key = keys.pop()
        count = count + 1 if key == old_key else 1
        self.state[slot] = key, count
        return count, count >= 3


def before_lookup(number, warned, policy):
    """Read-only proposal, before the next result is known. Presence only."""
    if policy == "sticky":
        return "hold" if warned else "query"
    if policy == "required":
        return "query" if number.strip() else "ask"
    raise ValueError("unknown policy")


def replay():
    monitors = [Monitor(m) for m in MODES]
    for session, calls in examples():
        for turn, call in enumerate(calls, 1):
            yield session, turn, call, tuple(m.observe(session, [call]) for m in monitors)


def followups():
    # Counterfactual pairs share a real replay prefix. Never feed the outcome
    # of the proposed fourth call to the decision function.
    for session, calls in examples():
        if session.startswith("L"):
            monitor = Monitor("fields")
            for call in calls:
                _, warned = monitor.observe(session, [call])
            for value in ("", "R-" + session[1:]):
                yield session, value, warned, before_lookup(value, warned, "sticky"), before_lookup(value, warned, "required")


if __name__ == "__main__":
    for session, turn, call, cells in replay():
        print(session, turn, call.query, call.number or "-", call.code,
              *(str(n) + ("!" if alert else "") for n, alert in cells))
    for row in followups():
        print("proposal", row)
