import unittest
from unit_converter import measure, name_of


class Units(unittest.TestCase):
    def test_measure(self):
        self.assertEqual(measure("公斤", 0.5), ("公克", 500))
        self.assertEqual(measure("公升", 1.2), ("毫升", 1200))
        self.assertEqual(measure("瓶", 1), ("瓶", 1))

    def test_alias(self):
        self.assertEqual(name_of("蕃茄"), "番茄")
        self.assertEqual(name_of("嫩豆腐"), "嫩豆腐")
