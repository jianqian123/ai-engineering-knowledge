import pytest
from solution import cases, decide, evaluate, summary


def test_paired_deletions():
    data = list(cases())
    assert len(data) == len({c.key for c in data}) == 12
    assert sum(c.gold <= c.source for c in data) == 8
    for full, missing in zip(data[1::3], data[2::3]):
        assert full.question == missing.question and full.gold == missing.gold
        assert full.source - {"E"} == missing.source


@pytest.mark.parametrize("mode,cutoff,expected", [
    ("score", 0.5, (4, 0, 0, 8, 4, 120)),
    ("gate", 0.5, (4, 4, 4, 0, 8, 120)),
    ("repair", 0.5, (8, 4, 0, 0, 12, 156)),
    ("score", 0.4, (8, 0, 0, 4, 8, 192)),
])
def test_metrics(mode, cutoff, expected):
    complete, missing, extra, promises, correct, words = expected
    assert summary(evaluate(mode, cutoff)) == dict(
        complete=complete, escalated_missing=missing, escalated_available=extra,
        bad_promises=promises, correct=correct, words=words)


@pytest.mark.parametrize("state,source,ids,action", [
    ("sealed", "GED", "G", "allow"),
    ("opened", "GED", "GE", "deny"),
    ("opened", "GD", "G", "review"),
    ("opened", "ED", "E", "review"),
    ("sealed", "", "", "review"),
    ("unknown", "GED", "G", "review"),
])
def test_repair(state, source, ids, action):
    given = set(source)
    assert decide(state, given, "repair") == (set(ids), action)
    assert given == set(source)


def test_never_invent_evidence():
    for case in cases():
        for cutoff in (0, 0.4, 0.5, 1):
            ids, action = decide(case.state, case.source, "repair", cutoff)
            assert ids <= case.source
            assert action == case.expected
            assert action == "review" or case.gold <= ids


def test_invalid_mode():
    with pytest.raises(ValueError):
        decide("sealed", {"G"}, "other")
