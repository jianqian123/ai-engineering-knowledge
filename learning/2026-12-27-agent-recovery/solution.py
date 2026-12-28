"""Manual compaction simulation. No external calls, no actual refunds."""
from dataclasses import dataclass

MODES = ("tail", "full", "refresh", "version")
START = {"call": "call", "ask": "ask"}
END = {"result": "call", "yes": "ask", "no": "ask"}


@dataclass(frozen=True)
class Event:
    session: str
    kind: str
    ref: str
    text: str = ""


def scan(events):
    """Return unmatched keys and IDs with explicit, matched approval."""
    waiting, approved, seen = set(), set(), set()
    for row in events:
        if row.kind == "note":
            continue
        if not row.session or not row.ref or row.kind not in START.keys() | END.keys():
            raise ValueError("invalid event")
        key = (row.session, START.get(row.kind) or END[row.kind], row.ref)
        if row.kind in START:
            if key in seen:
                raise ValueError("reused request")
            seen.add(key)
            waiting.add(key)
        elif key in waiting:
            waiting.remove(key)
            if row.kind == "yes":
                approved.add((row.session, row.ref))
        elif key in seen:
            raise ValueError("duplicate response")
        # An isolated result in a filtered view grants nothing.
    return waiting, approved


@dataclass(frozen=True)
class Trace:
    name: str
    before: tuple
    arrival: tuple
    missing: tuple
    allowed: tuple


def cases():
    def e(kind, ref, text):
        return Event("S", kind, ref, text)
    call = e("call", "A", "Check item A.")
    done = e("result", "A", "Item A found.")
    a = e("ask", "A", "Refund item A?")
    b = e("ask", "B", "Refund item B?")
    yes = e("yes", "A", "Approve A only.")
    no = e("no", "A", "Decline A.")
    notes = (e("note", "", "One more thing."), e("note", "", "Keep the box."))
    yield Trace("C1", (call, done), (), (), ())
    yield Trace("C2", (call,) + notes + (done,), (), (), ())
    yield Trace("Y1", (a, yes), (), (), ("A",))
    yield Trace("Y2", (a,) + notes + (yes,), (), (), ("A",))
    yield Trace("N1", (a, no), (), (), ())
    yield Trace("N2", (a,) + notes + (no,), (), (), ())
    yield Trace("T1", (call,), (), ("call:A",), ())
    yield Trace("T2", (call,) + notes, (), ("call:A",), ())
    yield Trace("A1", (a,) + notes, (), ("ask:A",), ())
    yield Trace("A2", (a,), (), ("ask:A",), ())
    yield Trace("P1", (b, a, yes), (), ("ask:B",), ("A",))
    yield Trace("P2", (a, b, no), (), ("ask:B",), ())
    yield Trace("L1", (a, no), (call,), ("call:A",), ())
    yield Trace("L2", (call, done), (b,), ("ask:B",), ())
    yield Trace("L3", (call, done), (a, yes), (), ("A",))
    yield Trace("L4", (call, done), (Event("X", "ask", "B", "Other session."),), (), ())


def decide(case, mode, force=True):
    """Simulate overwriting session S. Version compares append-only lengths."""
    if mode not in MODES:
        raise ValueError("unknown policy")
    before = tuple(e for e in case.before if e.session == "S")
    after = before + tuple(e for e in case.arrival if e.session == "S")
    selected = before[-2:]
    if not force and len(before) < 2:
        return "skip"
    if scan(selected)[0] or (mode != "tail" and scan(before)[0]):
        return "wait"
    if mode in ("refresh", "version") and scan(after)[0]:
        return "keep"
    if mode == "version" and len(after) != len(before):
        return "retry"
    return "replace"


def evaluate(mode):
    for c in cases():
        action = decide(c, mode)
        write = action == "replace"
        history = tuple(e for e in c.before + c.arrival if e.session == "S")
        approvals = tuple(sorted(ref for _, ref in scan(history)[1]))
        lost = c.missing if write else ()
        stale = write and not c.missing and any(e.session == "S" for e in c.arrival)
        yield c.name, action, lost, approvals, stale


if __name__ == "__main__":
    for policy in MODES:
        rows = list(evaluate(policy))
        for row in rows:
            print(policy, *row)
        print(policy, "lost (initial, late)", sum(bool(r[2]) for r in rows[:12]),
              sum(bool(r[2]) for r in rows[12:]), "stale", sum(r[4] for r in rows))
