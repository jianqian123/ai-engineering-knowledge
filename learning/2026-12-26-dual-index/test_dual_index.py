import pytest
if __package__:
    from . import solution as s
else:
    import solution as s


def test_labels_and_manuals():
    assert len(s.DOCS) == 12
    assert len(s.CASES) == len({r[0] for r in s.CASES}) == 12
    for name, query, needed, banned in s.CASES:
        assert len(needed) == (2 if name.startswith("M") else 1)
        assert not set(needed) & set(banned)
        hub = "h1s" if "h1s" in s.words(query) else "h1"
        assert {k for k, v in s.DOCS.items() if hub not in s.words(v[0])} == set(banned)
        assert set(needed) <= s.DOCS.keys()


def test_words():
    assert s.words("H1S? H1, F8.") == ["h1s", "h1", "f8"]


def test_score():
    assert s.score("Volt VOLT H1", "Volt H1S") == s.Fraction(1, 3)
    assert s.score("", "") == 0


@pytest.mark.parametrize("mode,totals,bounds", [
    ("A", (11, 7, 4, 572), (11, 11)),
    ("B", (12, 7, 5, 572), (12, 12)),
    ("C", (10, 7, 3, 538), (10, 12)),
])
def test_summary(mode, totals, bounds):
    rows = list(s.evaluate(mode))
    assert len(rows) == 12
    assert s.metrics(rows) == totals
    assert s.coverage_bounds(mode) == bounds


@pytest.mark.parametrize("mode", "ABC")
def test_distinct(mode):
    for _, query, _, _ in s.CASES:
        ids = s.retrieve(query, mode)
        assert len(ids) == len(set(ids)) == 3
        assert ids[:2] == s.rank(query, "A")[:2]
        assert ids[2] == min(s.third_options(query, mode))
        assert set(ids) <= s.DOCS.keys()


def test_stable_tie():
    reverse = dict(reversed(list(s.DOCS.items())))
    assert s.rank("zzzz", "B", reverse) == sorted(s.DOCS)


def test_s2():
    question = s.CASES[1][1]
    assert s.third_options(question, "C") == ["G", "H"]
    assert s.best_score(question, "C", s.DOCS["H"]) == s.Fraction(2, 9)
    assert s.retrieve(question, "B") == ["D", "L", "H"]


def test_n4():
    question = s.CASES[-1][1]
    assert s.third_options(question, "C") == ["B", "F", "H"]
    assert s.best_score(question, "B", s.DOCS["F"]) == s.Fraction(5, 13)
    assert ["".join(s.retrieve(question, m)) for m in "ABC"] == ["JEI", "JEF", "JEB"]


def test_contaminated_despite_full_coverage():
    rows = {r[0]: r for r in s.evaluate("B")}
    assert rows["M1"][3:] == (True, True)
    assert rows["M3"][3:] == (True, False)


def test_mode():
    with pytest.raises(ValueError):
        s.retrieve("Volt", "AB")
