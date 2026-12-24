"""Deterministic population baseline plus an informational CPU timing."""
import json
import math
import platform
import random
import statistics
import timeit
from solution import calculate_advantages

rng = random.Random(20261224)
groups = [[rng.randint(-100, 100) for _ in range(rng.randint(1, 16))]
          for _ in range(256)]
errors = []
for group in groups:
    mu = sum(group) / len(group)
    std = math.sqrt(sum((x - mu) ** 2 for x in group) / len(group))
    expected = [(x - mu) / (std + 1e-8) for x in group]
    actual = calculate_advantages(group)
    assert len(actual) == len(expected)
    errors.extend(abs(x - y) for x, y in zip(expected, actual))
assert max(errors) <= 1e-10
sample = [1, 2, 3, 4, 5]
timings = timeit.repeat(lambda: calculate_advantages(sample), repeat=5, number=1000)
print(json.dumps(dict(python=platform.python_version(), os=platform.system(),
                      machine=platform.machine(), groups=len(groups), rewards=len(errors),
                      max_abs_error=max(errors), tolerance=1e-10, seed=20261224,
                      median_us_per_group=round(statistics.median(timings)*1000, 3)), indent=2))
