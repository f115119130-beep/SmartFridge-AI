import unittest, tool_dispatcher as d


class Tools(unittest.TestCase):
    def test_reject(self):
        for name, args in [
            ("inventory", {}),
            ("propose_inventory", {}),
            ("fridge", {"request": 3}),
        ]:
            with self.assertRaises(ValueError):
                d.arguments("Live", name, args)

    def test_catalog(self):
        self.assertEqual(len(d.FUNCTIONS + d.TOOLS), 6)
        self.assertEqual(
            d.arguments("Text", "recipes", {"query": "晚餐"}), {"query": "晚餐"}
        )
