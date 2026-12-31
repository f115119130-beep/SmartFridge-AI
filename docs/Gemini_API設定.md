# Gemini 金鑰
使用自己的 Google AI Studio 金鑰。若金鑰曾外洩，請撤銷並換新。請不要將金鑰寫入程式、筆記本、錄影、截圖或 GitHub。
- Windows 執行 setup.bat 後，用記事本開啟 Windows_Local/.env，在 GEMINI_API_KEY= 後填值，儲存再重新啟動。不需要修改 .env.example。
- Colab 使用 Secrets。沒有金鑰時仍可用本機庫存、文字範例與食譜檢索。
- test_api.bat 只送出簡短文字，成功不代表 Live 模型有額度。請分別核對帳戶可用的文字與即時語音模型名稱。USE_EMBEDDINGS=0 預設關閉雲端向量檢索。
- 雲端服務可能使用額度。錄音選檔後立即送 Google。開始通話後會傳送麥克風內容。只使用已獲授權的資料。
