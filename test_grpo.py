from contract import contract_for
from solution import calculate_advantages
from example import run

TestReference = contract_for(calculate_advantages)


def test_extremes():
    assert calculate_advantages([-1e308, 1e308]) == [-1, 1]


def test_reward_reversal():
    groups = run()["groups"]
    short, evidence = (row["advantages"] for row in groups[1:3])
    assert short[0] > 0 > evidence[0]
    assert short[-1] < 0 < evidence[-1]
    assert groups[-1]["advantages"] == [0] * 4
