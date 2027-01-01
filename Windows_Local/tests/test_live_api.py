"""Opt-in handshake only. No microphone data."""

import os, sys, asyncio, json, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import sound


async def probe():
    if not sound.e.KEY:
        raise ValueError("請設定 GEMINI_API_KEY")
    async with sound.connect(
        sound.URL, additional_headers={"x-goog-api-key": sound.e.KEY}, open_timeout=15
    ) as ws:
        await ws.send(json.dumps(sound.setup()))
        if "setupComplete" not in json.loads(await asyncio.wait_for(ws.recv(), 20)):
            raise RuntimeError("Live setup failed")


@unittest.skipUnless(os.getenv("RUN_LIVE_TEST") == "1", "Live API requires opt-in")
class Online(unittest.TestCase):
    def test_setup(self):
        asyncio.run(probe())


if __name__ == "__main__":
    try:
        asyncio.run(probe())
    except Exception as exc:
        raise SystemExit("Live 連線失敗，請核對網路、金鑰與模型。" + type(exc).__name__)
    print("Live setup OK")
