"""Reference and practice share exactly the same behavioral contract."""
import math
from unittest import TestCase


class Contract:
    def test_known_example(self):
        actual = self.fn([1, 2, 3, 4, 5])
        self.assertEqual(len(actual), 5)
        for i, value in enumerate(actual):
            self.assertAlmostEqual(value, (i - 2) / (math.sqrt(2) + 1e-8), places=10)

    def test_population(self):
        self.assertAlmostEqual(self.fn([0, 2], 0.5)[1], 2 / 3, places=10)

    def test_constant(self):
        self.assertEqual(list(self.fn([-2, -2, -2])), [0, 0, 0])

    def test_single(self):
        self.assertEqual(list(self.fn([3])), [0])

    def test_empty(self):
        with self.assertRaises(ValueError):
            self.fn([])

    def test_nonfinite(self):
        for x in (math.nan, math.inf, -math.inf):
            with self.subTest(x=x), self.assertRaises(ValueError):
                self.fn([0, x])

    def test_types(self):
        for x in ("123", [False], ["1"], [[0]], {1, 2}, None):
            with self.subTest(x=x), self.assertRaises(TypeError):
                self.fn(x)

    def test_epsilon(self):
        for x in (0, -1, math.inf, math.nan):
            with self.subTest(x=x), self.assertRaises(ValueError):
                self.fn([1, 2], x)
        for x in ("1", True):
            with self.subTest(x=x), self.assertRaises(TypeError):
                self.fn([1, 2], x)

    def test_order_and_center(self):
        source = [-4, 0, 5, 5]
        actual = self.fn(source)
        self.assertAlmostEqual(sum(actual), 0, places=10)
        self.assertEqual(source, [-4, 0, 5, 5])
        self.assertLess(actual[0], actual[1])
        self.assertEqual(actual[2], actual[3])

    def test_offset(self):
        for a, b in zip(self.fn([-1, 2, 0]), self.fn([9, 12, 10])):
            self.assertAlmostEqual(a, b, places=10)

    def test_small_difference(self):
        self.assertAlmostEqual(self.fn([0, 2e-8])[1], 0.5, places=10)


def contract_for(function):
    class AdvantageTests(Contract, TestCase):
        fn = staticmethod(function)
    return AdvantageTests
