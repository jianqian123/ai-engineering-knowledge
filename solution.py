"""CPU reference for a single GRPO reward group. Python 3.9+, no dependencies."""
import math
from numbers import Real
from statistics import mean, pstdev


def calculate_advantages(rewards, epsilon=1e-8):
    """Return group-relative advantages, using population standard deviation."""
    if isinstance(epsilon, bool) or not isinstance(epsilon, Real):
        raise TypeError("epsilon must be numeric")
    if not math.isfinite(epsilon) or epsilon <= 0:
        raise ValueError("epsilon must be positive and finite")
    if isinstance(rewards, (str, bytes, dict, set)):
        raise TypeError("expected an ordered sequence of rewards")
    values = list(rewards)
    if not values:
        raise ValueError("empty reward group")
    if any(isinstance(x, bool) or not isinstance(x, Real) for x in values):
        raise TypeError("rewards must be real numbers")
    if not all(math.isfinite(x) for x in values):
        raise ValueError("non-finite reward")
    # Scaling keeps the subtraction safe even for very large opposite rewards.
    scale = max(max(abs(x) for x in values), epsilon)
    scaled = [x / scale for x in values]
    center = mean(scaled)
    sigma = pstdev(scaled)
    if sigma == 0:
        return [0.0] * len(values)
    return [(x - center) / (sigma + epsilon / scale) for x in scaled]
