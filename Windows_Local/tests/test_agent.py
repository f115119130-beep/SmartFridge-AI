import tempfile, unittest
from unittest.mock import Mock, patch
from pathlib import Path
import assistant_core as a
import engine as e
import bridge


class Tools(unittest.TestCase):
    def test_clean(self):
        self.assertEqual(a.clean("三科雞旦和兩棵青菜"), "三顆雞蛋和兩棵青菜")

    def test_vectors(self):
        with (
            tempfile.TemporaryDirectory() as d,
            patch.object(a, "CACHE", Path(d) / "data"),
            patch.object(
                a, "embed", side_effect=[[[1, 0], [0, 1]], [[1, 0]], [[0, 1]]]
            ) as model,
        ):
            self.assertEqual(a.dense(["a", "b"], "q", "mock"), [1, 0])
            self.assertEqual(a.dense(["a", "b"], "z", "mock"), [0, 1])
            self.assertEqual(model.call_count, 3)

    def test_fallback(self):
        with patch.object(a, "dense", side_effect=ValueError()):
            data = a.search(e.BOOK, "番茄炒蛋", [], "mock")
            self.assertIn("TF-IDF", data["method"])
            self.assertEqual(data["recipes"][0]["title"], "番茄炒蛋")

    def test_multi(self):
        def reply(name, query):
            r = Mock()
            r.json.return_value = {
                "candidates": [
                    {
                        "content": {
                            "role": "model",
                            "parts": [
                                {
                                    "thoughtSignature": "test",
                                    "functionCall": {
                                        "name": name,
                                        "args": {"query": query},
                                    },
                                }
                            ],
                        }
                    }
                ]
            }
            return r

        s = {"trace": [dict(tool="old", result="old")]}
        ctx = {"message": "庫存夠嗎", "inventory": [{"name": "雞蛋"}]}
        ask = Mock(return_value={"answer": "缺番茄"})
        with patch.object(
            a.httpx,
            "post",
            side_effect=[
                reply("inventory", ""),
                reply("missing", "番茄炒蛋"),
                reply("missing", "番茄炒蛋"),
            ],
        ):
            a.agent(s, ctx, None, "mock", "mock", e.BOOK, ask)
        self.assertEqual(len(ctx["lookups"]), 2)
        self.assertEqual(ctx["lookups"][1]["result"]["missing"], ["番茄"])
        self.assertEqual(ctx["recent_tools"][0]["tool"], "old")
        ask.assert_called_once()

    def test_live(self):
        bridge.reset()
        bridge.events.put(dict(role="user", text="三科雞蛋"))
        bridge.events.put(dict(tool="get_inventory", result={"items": []}))
        s = {}
        bridge.collect(s)
        self.assertEqual(s["history"][0][1], "三顆雞蛋")
        self.assertEqual(bridge.context["trace"][-1]["result"], {"items": []})
        bridge.reset()
