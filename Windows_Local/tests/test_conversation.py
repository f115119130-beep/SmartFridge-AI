import unittest, tempfile
from unittest.mock import patch
from pathlib import Path
import engine as e


class Conversation(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        p = patch.multiple(e, DB=Path(tmp.name) / "tmp.db", KEY="")
        p.start()
        self.addCleanup(p.stop)
        self.state = {}

    def test_confirm_button(self):
        e.respond(self.state, "幫我新增三顆雞蛋，欸不對，是五顆。")
        e.respond(self.state, "確認")
        self.assertEqual(e.store()[1], [])
        e.respond(self.state, "確認變更", approve=True)
        self.assertEqual(e.store()[1][0]["qty"], 5)

    def test_batch(self):
        e.respond(self.state, "新增兩瓶牛奶、三顆雞蛋")
        e.respond(self.state, "雞蛋改成五顆")
        self.assertEqual(len(self.state["pending"]["changes"]), 2)
        e.respond(self.state, "取消變更")
        self.assertNotIn("pending", self.state)
        self.assertEqual(e.store()[1], [])

    def test_ambiguous(self):
        e.respond(self.state, "我剛剛買了一些青菜")
        self.assertNotIn("pending", self.state)
