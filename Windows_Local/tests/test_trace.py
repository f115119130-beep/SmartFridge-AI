import unittest, tool_monitor
from monitoring.trace import note


class Trace(unittest.TestCase):
    def test_hidden(self):
        state = {}
        for i in range(15):
            note(state, "<test>", dict(token="SECRET", email="foo@example.org"))
        self.assertEqual(len(state["trace"]), 10)
        html = tool_monitor.events(state["trace"])
        for x in ("<test>", "SECRET", "foo@example.org"):
            self.assertNotIn(x, html)
