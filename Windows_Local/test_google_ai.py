import sys, subprocess
import engine as e


def main():
    if "--live" in sys.argv:
        raise SystemExit(
            subprocess.call(
                [sys.executable, str(e.ROOT / "tests" / "test_live_api.py")]
            )
        )
    if not e.KEY:
        raise SystemExit("請先在 .env 設定 GEMINI_API_KEY。")
    try:
        r = e.httpx.post(
            "https://generativelanguage.googleapis.com/v1beta/models/"
            + e.MODEL.removeprefix("models/")
            + ":generateContent",
            headers={"x-goog-api-key": e.KEY},
            json={"contents": [{"parts": [{"text": "Reply OK"}]}]},
            timeout=30,
        )
        if r.status_code != 200:
            raise SystemExit(f"HTTP {r.status_code}，請檢查模型、金鑰與額度。")
        if not r.json().get("candidates"):
            raise SystemExit("未取得回答")
        print(e.MODEL, "OK（只測文字，不測 Live）")
    except e.httpx.HTTPError as err:
        raise SystemExit("連線失敗 " + type(err).__name__)


if __name__ == "__main__":
    main()
