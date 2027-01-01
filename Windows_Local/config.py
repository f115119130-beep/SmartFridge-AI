from pathlib import Path
import os, json
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")
KEY = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY", "")
MODEL = os.getenv("GEMINI_CHAT_MODEL", "gemini-3.1-flash-lite").removeprefix("models/")
LIVE = os.getenv("GEMINI_LIVE_MODEL", "gemini-3.1-flash-live-preview").removeprefix(
    "models/"
)
VOICE = os.getenv("GEMINI_LIVE_VOICE", "Kore")


def knowledge(file):
    return json.loads((ROOT / "knowledge" / file).read_text("utf8"))
