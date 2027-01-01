## 快速驗收

依序執行 `setup.bat`、`check.bat`、`start.bat`。啟動後開啟 http://127.0.0.1:7870/ 。[操作案例](../docs/AI_WORKFLOW.md)。設定 .env 後可選用 `test_api.bat` 測試文字或 `test_api.bat --live` 測試 Live 連線，可能使用 API 額度。連線測試不會使用麥克風。

# 小冰 SmartFridge AI
本機單人單頁版。包含 Gradio、食譜、SQLite、圖文與待確認提案。語音改用瀏覽器音訊與 Python WebSocket 直接串接 Gemini Live，與網頁共用 7870。無須 Pipecat、Node、.live 或 regex。請維持 Windows 安全設定。若 Windows 仍阻擋其他元件，保留檔名與錯誤供管理員檢查。

## Windows
1. 解壓縮後使用 Windows_Local，請另存於新資料夾。Python 3.11 或 3.12，先雙擊 setup.bat。預設使用使用者資料夾下的 .conda/envs/ai26 建立專案專用 .venv，找不到則用 PATH 的 Python。
2. 編輯新資料夾 .env，填 GEMINI_API_KEY，存檔後雙擊 start.bat。舊版如仍占用 7870，先在舊視窗按 Ctrl+C。開啟 http://127.0.0.1:7870/ ，請保持視窗開啟。新版另建 pantry.sqlite，沒有搬移或清除舊資料。
3. Chrome 允許麥克風後即可通話。建議使用耳機。按結束通話可停止傳音，斷線按開始重連。回音嚴重可設 ECHO_GUARD=1 再重啟，播放中暫停收音，無法插話。暫時不支援自動重連。
4. 沒有金鑰可用「新增3顆雞蛋」、查看冰箱、推薦晚餐。圖片、轉錄與通話需要相應模型權限。文字可用不代表 Live 權限可用。可在 .env 指定 GEMINI_LIVE_MODEL 和 GEMINI_CHAT_MODEL。USE_EMBEDDINGS=0 預設本地食譜檢索以節省額度。

## 使用
選「上傳錄音」即送至 Google 轉文字，支援 MP3、M4A、WAV、OGG、FLAC，單檔 8 MB 內，實際支援依編碼及模型而定。請等轉錄完成，核對輸入框再按送出。照片用迴紋針。通話、近期圖文與庫存可能送往 Google，可能消耗額度。請使用取得授權的資料。所有異動都要按「確認變更」，僅用口頭確認不會寫入。食譜用量為兩人份估算，包裝容量不明時請核對單位。
只限自己使用，勿公開轉發服務，勿上傳 .env 或私人資料。更換使用者前先結束通話、關閉程式。測試指令為 .venv\\Scripts\\python.exe -m unittest discover -s tests

## 從 4.3 更新
關閉舊版並備份整個 Windows_Local。在新資料夾首次啟動前，可從舊 Windows_Local 複製 .env、pantry.sqlite。也可直接將本版 Windows_Local 的內容複製到原 4.3 的 Windows_Local，保留本來的 .env、.venv 和 pantry.sqlite。套件沒有變更，重新執行 start.bat 並重新整理網頁。
語音說「冰箱裡有什麼？」應看到【庫存查詢】。展開 AI 執行紀錄，查看 Live · get_inventory 的 items（空陣列表示庫存為空）。接著說「新增三顆雞蛋」，檢查 Live · propose_inventory，再按確認變更。取消則不入庫。若沒有 Live 工具紀錄，可按新對話重新連線或使用文字輸入。
