# Windows 本機安裝
範例假設解壓後可見 C:\SmartFridge-AI\Windows_Local\app.py。請改用實際解壓位置。在 Anaconda PowerShell Prompt 執行以下指令。
```powershell
conda activate ai26
Set-Location C:\SmartFridge-AI\Windows_Local
.\setup.bat
notepad .env
```
確認使用 64 位元 Python 3.11 或 3.12。第一次需要網路下載套件。安裝完成按任意鍵。設定金鑰後儲存，接著執行
```powershell
.\check.bat
.\start.bat
```
瀏覽器開啟 http://127.0.0.1:7870/ 。保留這個視窗，結束時按 Ctrl+C。之後直接雙擊 start.bat。若要測文字模型，在同一資料夾執行 .\test_api.bat。

舊 V4.3 系列需先關閉程式，另備份 pantry.sqlite，僅在新資料夾尚無庫存時複製過來。V3 的 data/fridge.db 結構不同，不能直接改名使用。
