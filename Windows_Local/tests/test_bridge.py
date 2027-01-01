from unittest import TestCase
from unittest.mock import patch
import bridge, engine, tempfile
from pathlib import Path


class Bridge(TestCase):
    def setUp(self):
        bridge.reset()
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        p = patch.multiple(engine, DB=Path(d.name) / "tmp.db", KEY="")
        p.start()
        self.addCleanup(p.stop)

    def test_voice(self):
        s = {}
        for role, t in [("user", "晚餐"), ("bot", "番茄"), ("bot", "炒蛋")]:
            bridge.events.put(dict(role=role, text=t))
        bridge.collect(s)
        self.assertEqual(s["history"][-1][1], "番茄炒蛋")
        self.assertEqual(bridge.context["history"], s["history"])
        self.assertIn("下一步", s["opts"])

    def test_confirm(self):
        s = {}
        bridge.events.put(
            dict(
                proposal=dict(
                    version=0, changes=[dict(name="雞蛋", delta=2, unit="顆")]
                )
            )
        )
        bridge.collect(s)
        self.assertFalse(engine.store()[1])
        engine.respond(s, "確認變更", approve=True)
        self.assertEqual(engine.store()[1][0]["qty"], 2)

    def test_snapshot(self):
        bridge.sync({"pic": "image", "history": [["user", "問題"]]})
        self.assertEqual(bridge.context["pic"], "image")
        bridge.reset()
        self.assertIsNone(bridge.context["pic"])
