# Privacy and data handling / 資料與隱私

Use this app as a single-user demo. Keep the URL private. Use sample groceries and recordings you have permission to process.

- Gemini can receive conversation context, inventory, recipe excerpts, photos and streamed audio. Uploading a recording sends it for transcription immediately. Optional cloud embeddings send text to Google.
- Keep keys in Windows_Local/.env or Colab Secrets. Do not publish database files, recordings, logs or private screenshots.
- The activity panel filters some sensitive values. Free text can still identify people. Review before sharing. New chat clears session history and keeps confirmed inventory.
- The local pantry.sqlite file contains inventory and changes. Colab storage is temporary. Keep downloaded backups private.

請單人使用。錄音一上傳就會送 Google 轉文字，請先取得授權。使用雲端模型時，對話、照片、語音、食材和食譜內容可能送至 Google。請勿公開金鑰、私人錄音及資料庫。紀錄僅遮蔽部分敏感資訊，分享前請人工檢查。新對話不會清除已確認的庫存。
