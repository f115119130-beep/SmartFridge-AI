import unittest
from validation import validate, Rejected


class Rules(unittest.TestCase):
    def test_invalid(self):
        for n in [0, True, 0.0001, float("nan"), float("inf"), 100001]:
            with self.assertRaises(Rejected):
                validate([dict(name="豆腐", delta=n, unit="盒")], [])

    def test_atomic(self):
        with self.assertRaises(Rejected) as caught:
            validate([dict(name="雞蛋", unit="顆", delta=n) for n in (2, -3)], [])
        self.assertEqual(caught.exception.rule, "R04")
