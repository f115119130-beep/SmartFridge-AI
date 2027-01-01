import unittest, tempfile, engine as e
from unittest.mock import patch


class Journey(unittest.TestCase):
    def test_flow(self):
        with (
            tempfile.TemporaryDirectory() as root,
            patch.multiple(e, KEY="", DB=e.Path(root) / "demo.sqlite"),
        ):
            s = {}
            for t in ["新增0.5公斤豬肉", "扣除200公克豬肉"]:
                e.respond(s, t)
                e.respond(s, "確認變更", approve=True)
                e.respond(s, "確認變更", approve=True)
            self.assertEqual(e.store(), (2, [dict(name="豬肉", unit="公克", qty=300)]))
            e.respond(s, "扣除400公克豬肉")
            self.assertEqual(s["trace"][-1]["rules"], ["R04"])
            self.assertFalse(s.get("pending"))
