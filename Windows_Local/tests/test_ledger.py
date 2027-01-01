from unittest import TestCase
from unittest.mock import patch
import tempfile, sqlite3, json
from contextlib import closing
from pathlib import Path
import engine as e, bridge, sound
from ledger import history


class Ledger(TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        p = patch.multiple(e, DB=Path(tmp.name) / "pantry.sqlite", KEY="")
        p.start()
        self.addCleanup(p.stop)
        bridge.reset()
        self.s = {}

    def approve(self):
        return e.respond(self.s, "確認變更", approve=True)

    def test_correct_and_cancel(self):
        e.respond(self.s, "帮我新增三颗鸡蛋、两瓶牛奶")
        e.respond(self.s, "鸡蛋改成五颗")
        self.assertIn("還沒有", history())
        self.approve()
        self.assertIn("1 批 · 2 種食材", history())
        self.assertIn("+5 顆", history("鸡蛋"))
        e.respond(self.s, "新增一盒豆腐")
        e.respond(self.s, "取消變更")
        self.assertNotIn("豆腐", history())

    def test_modes(self):
        for t in ["新增五顆雞蛋", "用掉兩顆雞蛋", "雞蛋改成九顆"]:
            e.respond(self.s, t)
            self.approve()
        self.assertIn("庫存 5 → 3 顆", history("", "扣除", "今天"))
        self.assertIn("庫存 3 → 9 顆", history("", "調整", "近 7 天"))
        self.assertIn("3 批", history("", "全部異動"))
        self.assertIn("1 批", history())

    def test_rollback(self):
        row = dict(name="牛奶", unit="瓶", delta=2)
        with self.assertRaises(ValueError):
            e.store([row, dict(row, delta=-3)], 0)
        self.assertIn("還沒有", history())
        e.store([row], 0)
        with self.assertRaises(ValueError):
            e.store([row], 0)
        self.assertIn("1 筆明細", history())

    def test_old_database(self):
        with closing(sqlite3.connect(e.DB)) as c, c:
            c.execute("CREATE TABLE pantry(v integer, body text)")
            c.execute(
                "INSERT INTO pantry VALUES(7,?)",
                (json.dumps([dict(name="鸡蛋", unit="颗", qty=3)]),),
            )
        self.assertIn("還沒有", history())
        e.respond(self.s, "新增兩顆雞蛋")
        self.approve()
        self.assertIn("庫存 3 → 5 顆", history())
        self.assertEqual(len(e.store()[1]), 1)

    def test_live(self):
        for role, text in [
            ("user", "请帮我查库存"),
            ("assistant", "冰箱里有鸡蛋和面条"),
        ]:
            bridge.events.put(dict(role=role, text=text))
        bridge.collect(self.s)
        self.assertIn("雞蛋和麵條", self.s["log"][-1]["content"])
        sound.dispatch(dict(name="propose_inventory", args={"request": "新增两瓶鲜奶"}))
        bridge.collect(self.s)
        self.assertIn("還沒有", history())
        self.approve()
        self.assertIn("鮮奶", history())

    def test_ai(self):
        with (
            patch.object(e, "KEY", "mock"),
            patch.object(
                e, "agent", return_value={"answer": "鸡蛋炒面", "chips": ["换一道"]}
            ),
        ):
            self.assertEqual(
                e.respond(self.s, "午餐想吃什麼"), ("雞蛋炒麵", ["換一道"])
            )

    def test_period(self):
        e.store([dict(name="水餃", unit="顆", delta=15)], 0)
        with closing(sqlite3.connect(e.DB)) as c, c:
            c.execute("UPDATE movements SET at=0")
        self.assertNotIn("水餃", history("", "入庫", "近 30 天"))
        self.assertIn("1970/01/01", history())

    def test_uploaded_audio(self):
        with patch.object(e, "KEY", "mock"), patch("sound.httpx.post") as post:
            post.return_value.status_code = 200
            post.return_value.json.return_value = {
                "candidates": [
                    {"content": {"parts": [{"text": '{"text":"请新增两颗鸡蛋"}'}]}}
                ]
            }
            voice = e.DB.with_suffix(".wav")
            voice.write_bytes(b"example")
            self.assertEqual(sound.transcript(voice), "請新增兩顆雞蛋")
