import unittest, tempfile
from pathlib import Path
from unittest.mock import patch
import sound


class SoundTests(unittest.TestCase):
    @patch.object(sound.e, "KEY", "test")
    @patch("sound.httpx.post")
    def test_formats(self, post):
        post.return_value.status_code = 200
        post.return_value.json.return_value = {
            "candidates": [{"content": {"parts": [{"text": '{"text":"雞蛋五顆"}'}]}}]
        }
        with tempfile.TemporaryDirectory() as tmp:
            for ext, mime in sound.TYPES.items():
                p = Path(tmp) / ("a" + ext)
                p.write_bytes(b"abc")
                self.assertEqual(sound.transcript(p), "雞蛋五顆")
                self.assertEqual(
                    post.call_args.kwargs["json"]["contents"][0]["parts"][1][
                        "inlineData"
                    ]["mimeType"],
                    mime,
                )

    @patch.object(sound.e, "KEY", "test")
    @patch("sound.httpx.post")
    def test_reject(self, post):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "empty.wav"
            p.touch()
            for f in (p, "file.txt"):
                with self.assertRaises(ValueError):
                    sound.transcript(f)
            post.assert_not_called()
