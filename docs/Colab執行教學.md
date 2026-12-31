# Colab 開站
1. 開啟 https://colab.research.google.com/ ，上傳 SmartFridge_AI_Full.ipynb。使用 CPU 即可。
2. 左側鑰匙新增 GEMINI_API_KEY，開啟筆記本存取權。需要時可另設 GEMINI_CHAT_MODEL 及 GEMINI_LIVE_MODEL。
3. 閱讀第一格，依序執行第 2 至 5 格，點「開啟小冰」。網站透過 Colab 執行階段代理連線。不要把本機的 127.0.0.1 網址當作 Colab 網址。
4. 在新分頁操作。瀏覽器若限制麥克風或代理不支援 WebSocket，請用上傳錄音或改以 Windows 測試即時語音。
5. 第 6 格可跑離線測試。第 7 格可下載 pantry.sqlite。中斷執行階段前請先備份。兩平台不會自動同步。
