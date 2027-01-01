import unittest, tempfile
from unittest.mock import patch
import engine as e


class Core(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        p = patch.multiple(e, DB=e.Path(tmp.name) / "test.sqlite", KEY="")
        p.start()
        self.addCleanup(p.stop)
        self.s = {}

    def test_commit(self):
        e.respond(self.s, "新增3顆雞蛋")
        self.assertEqual(e.store()[1], [])
        e.respond(self.s, "確認變更", approve=True)
        self.assertEqual(e.store()[1][0]["qty"], 3)

    def test_cancel(self):
        e.respond(self.s, "新增3顆雞蛋")
        e.respond(self.s, "取消變更")
        self.assertFalse(self.s.get("pending"))
        self.assertEqual(e.store()[0], 0)

    def test_atomic(self):
        with self.assertRaises(ValueError):
            e.store(
                [
                    dict(name="豆腐", unit="盒", delta=2),
                    dict(name="蛋", unit="顆", delta=-1),
                ],
                0,
            )
        self.assertEqual(e.store(), (0, []))

    def test_stale(self):
        x = [dict(name="豆腐", unit="盒", delta=2)]
        e.store(x, 0)
        with self.assertRaises(ValueError):
            e.store(x, 0)

    def test_image_context(self):
        file = e.DB.with_suffix(".png")
        e.Image.new("RGB", (20, 20)).save(file)
        with (
            patch(
                "assistant_core.httpx.post", side_effect=e.httpx.ConnectError("mock")
            ),
            patch.object(e, "KEY", "mock"),
            patch.object(
                e, "ask", return_value={"answer": "ok", "chips": ["換一道"]}
            ) as model,
        ):
            e.respond(self.s, "看圖", file)
            e.respond(self.s, "怎麼煮")
            self.assertTrue(model.call_args.args[1])
            self.assertEqual(model.call_args_list[0].args[1], model.call_args.args[1])

    def test_recipe(self):
        self.assertIn("番茄炒蛋", e.respond(self.s, "番茄炒蛋")[0])
