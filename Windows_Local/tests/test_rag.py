import unittest, engine as e
from recipe_matcher import compare


class Recipes(unittest.TestCase):
    def test_data(self):
        self.assertEqual(len(e.BOOK), 50)
        for row in e.BOOK:
            self.assertEqual(row["needs"], [x["name"] for x in row["ingredients"]])
            self.assertTrue(all(x["qty"] > 0 for x in row["ingredients"]))

    def test_unknown(self):
        recipe = next(x for x in e.BOOK if x["title"] == "香蕉牛奶")
        result = compare(recipe, [dict(name="牛奶", qty=1, unit="瓶")])
        self.assertIsNone(next(x for x in result if x["name"] == "牛奶")["shortage"])

    def test_eggs(self):
        recipe = e.search(e.BOOK, "番茄炒蛋", [dict(name="雞蛋", unit="顆", qty=1)])[
            "recipes"
        ][0]
        self.assertEqual(
            next(x for x in recipe["portions"] if x["name"] == "雞蛋")["shortage"], 2
        )
