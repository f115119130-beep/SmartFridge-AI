import unittest, tempfile, asyncio, json
from pathlib import Path
from unittest.mock import patch
import engine as e, bridge as b, sound


class Inventory(unittest.TestCase):
    def setUp(self):
        b.reset()
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        for p in (
            patch.multiple(e, DB=Path(tmp.name) / "test.db", KEY="test"),
            patch.object(
                e, "agent", side_effect=AssertionError("Unexpected cloud call")
            ),
        ):
            p.start()
            self.addCleanup(p.stop)

    def test_commands(self):
        s = {}
        e.respond(s, "我今天買了兩瓶牛奶、三顆雞蛋，還有一包金針菇。")
        e.respond(s, "雞蛋改成五顆")
        self.assertEqual(e.store()[1], [])
        e.respond(s, "確認變更", approve=True)
        self.assertEqual([x["qty"] for x in e.store()[1]], [2, 5, 1])
        self.assertEqual(e.respond(s, "冰箱裡面還剩多少牛奶？")[0], "牛奶 2 瓶")
        self.assertIn("不足", e.respond(s, "扣掉六顆雞蛋")[0])
        e.respond(s, "移除牛奶")
        e.respond(s, "取消變更")
        self.assertEqual(len(e.store()[1]), 3)

    def test_websocket(self):
        calls = [
            {"id": "a", "name": "get_inventory"},
            {
                "id": "b",
                "name": "propose_inventory",
                "args": {"request": "幫我新增三顆雞蛋。"},
            },
            {"id": "c", "name": "get_inventory", "args": {}},
        ]
        replies = []
        s = {}

        class Gem:
            async def __aenter__(self):
                return self

            async def __aexit__(self, *a):
                pass

            async def recv(self):
                return '{"setupComplete":{}}'

            async def send(self, raw):
                msg = json.loads(raw)
                if "toolResponse" in msg:
                    replies.extend(msg["toolResponse"]["functionResponses"])
                else:
                    self.names = [
                        x["name"]
                        for x in msg["setup"]["tools"][0]["functionDeclarations"]
                    ]

            async def __aiter__(self):
                for i, c in enumerate(calls):
                    assert c["name"] in self.names
                    yield json.dumps({"toolCall": {"functionCalls": [c]}})
                    b.collect(s)
                    if i == 1:
                        assert e.store()[1] == [] and s["pending"]
                        e.respond(s, "確認變更", approve=True)
                        b.sync(s)

        class Client:
            query_params = {"t": sound.TOKEN}
            headers = {"origin": "http://127.0.0.1:7870"}

            async def accept(self):
                pass

            async def close(self):
                pass

            async def receive_bytes(self):
                await asyncio.sleep(30)

            async def send_json(self, d):
                assert d.get("ready")

        with patch.object(sound, "connect", return_value=Gem()):
            asyncio.run(sound.live(Client()))
        self.assertEqual([r["id"] for r in replies], list("abc"))
        self.assertEqual(replies[0]["response"]["items"], [])
        self.assertEqual(replies[1]["response"]["status"], "pending_confirmation")
        self.assertEqual(replies[2]["response"]["summary"], "雞蛋 3 顆")
