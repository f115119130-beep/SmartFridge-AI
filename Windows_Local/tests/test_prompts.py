import unittest, sound, engine
from prompt_loader import load


class Prompts(unittest.TestCase):
    def test_loaded(self):
        self.assertIn(load("live_voice"), str(sound.setup()))
        self.assertIn(load("recipe"), engine.PROMPT)
        self.assertIn("照片", load("vision"))
