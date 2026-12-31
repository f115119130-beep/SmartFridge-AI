# SmartFridge AI 小冰－結合工具呼叫與 RAG 的多模態智慧冰箱語音助手

[English](README.md) | **繁體中文**

> 小冰讓在家做飯的人用說話、打字或拍照的方式，記錄買了什麼、用掉多少，再用手邊的食材找出今晚能做的料理。

**F115119130 梁翊萱** · 小冰

## 示範影片

[![觀看小冰智慧冰箱助手示範影片](https://img.youtube.com/vi/HZSuf9bm9mE/hqdefault.jpg)](https://youtu.be/HZSuf9bm9mE)

[在 YouTube 觀看完整影片（3 分 30 秒）](https://youtu.be/HZSuf9bm9mE)

影片保留使用者的中文對話原聲，搭配英文旁白與字幕。英文旁白和小冰的回覆使用合成語音。

[0:20 模型與輸入方式](https://youtu.be/HZSuf9bm9mE?t=20) · [0:35 工具呼叫](https://youtu.be/HZSuf9bm9mE?t=35) · [0:47 庫存防錯](https://youtu.be/HZSuf9bm9mE?t=47) · [1:19 食譜檢索](https://youtu.be/HZSuf9bm9mE?t=79) · [1:35 即時語音](https://youtu.be/HZSuf9bm9mE?t=95) · [2:43 入庫紀錄](https://youtu.be/HZSuf9bm9mE?t=163) · [2:59 錄音轉文字](https://youtu.be/HZSuf9bm9mE?t=179) · [3:09 圖片辨識](https://youtu.be/HZSuf9bm9mE?t=189)

## 系統截圖

| 即時語音對話 | 庫存不足時的防錯提示 |
|---|---|
| ![通話已連線，小冰正在聆聽](images/live_voice.png) | ![只剩兩顆雞蛋，要求扣掉四顆時，小冰請使用者重新指定數量](images/error_prevention.png) |
| 開始通話後，看到「小冰正在聽」就可以直接說話。 | 使用者說「扣掉四顆雞蛋」，但庫存只有兩顆。小冰會詢問要改扣兩顆，還是指定其他數量。 |

### 小冰實際呼叫了哪些工具？

在另一次對話中，`get_inventory` 查到冰箱是空的，接著 `propose_inventory` 提出新增兩顆雞蛋的提案。紀錄中的 `written: false` 和 `status: pending_confirmation` 表示系統正在等待確認，尚未入庫。此時仍可更正或取消。

![即時語音工具先查到空庫存，再提出新增兩顆雞蛋的待確認提案](images/tool_calling.png)

<details>
<summary>上傳錄音與核對逐字稿</summary>

| 選取錄音檔 | 核對轉錄結果後再送出 |
|---|---|
| ![選擇要上傳的錄音檔](images/audio_upload.png) | ![逐字稿自動填入對話框，可修改後再送出](images/speech_to_text.png) |

這段錄音提到買了一瓶鮮奶，昨天買的豆腐也吃完了。使用者可以先修正逐字稿，轉文字本身不會改動庫存。

</details>

<details>
<summary>上傳冰箱照片與辨識食材</summary>

| 在對話框附上照片 | 查看辨識結果與料理建議 |
|---|---|
| ![附上冰箱照片並輸入辨識食材](images/image_upload.png) | ![小冰辨識多種蔬菜，估計約有四顆雞蛋](images/image_recognition.png) |

小冰估計照片中約有四顆雞蛋，並推薦蔬菜烘蛋。照片中的估計值不會自動覆蓋已存的庫存數量。

</details>

<details>
<summary>在入庫紀錄查看同一批食材</summary>

![同一批入庫一顆雞蛋和一個豆腐，兩項庫存都從零變為一](images/inventory_history.png)

這個範例中，雞蛋和豆腐在同一次確認後入庫。紀錄會顯示時間，以及每項食材異動前後的數量。

</details>

<details>
<summary>更正數量與查看晚餐建議</summary>

| 核對入庫提案 | 查看晚餐建議 | 查閱入庫紀錄 |
|---|---|---|
| ![待確認的三顆雞蛋與兩顆番茄](images/review.png) | ![用掉兩顆雞蛋後的晚餐建議](images/dinner.png) | ![按批次顯示已確認的異動](images/history.png) |

為什麼前兩張截圖都顯示**三顆雞蛋**？第一張是尚未確認的數量。我先把三顆更正為五顆再入庫，接著用掉兩顆。第二張的三顆才是實際剩餘庫存。

</details>

## 1. 解決的問題與使用對象

| 項目 | 說明 |
|---|---|
| 使用情境 | 晚餐備料時雙手正忙，想知道冰箱裡還有什麼。 |
| 使用對象 | 自己採買、管理食材的學生與家庭料理者。 |
| 目前的困難 | 購物收據記得買了幾顆蛋，卻不會記下早餐用掉幾顆。 |
| 專題目標 | 在同一段對話中記錄用量，接著詢問可以煮什麼。 |
| 系統優勢 | 入庫前能更正語音辨識的數量，確認後能回查異動紀錄。 |

## 2. 主要功能

- 用台灣華語與小冰即時對話，或上傳錄音，核對並編輯逐字稿。
- 上傳冰箱照片，詢問小冰辨識到哪些食材。
- 一次新增多項食材、更正數量，或記錄料理後的用量。
- 根據已存食材尋找料理，列出缺少的食材。
- 按食材、日期或異動類型查詢已確認的紀錄。

## 3. 系統如何運作

### 系統架構

![語音、文字及照片如何連到 Python 工具、食譜檢索與 SQLite](images/architecture.png)

Gradio 將訊息交給本機 Python 伺服器，明確的庫存指令可在本機直接處理。即時對話時，Gemini Live 可透過 WebSocket 要求呼叫工具，Python 執行後再將結果傳回模型。詢問料理時，Python 會從本機 50 道食譜中排序篩選，將最相關的三道提供給 Gemini 作為回答依據。使用者按下「確認變更」後，系統才會寫入庫存。

### 技術與框架

| 類別 | 採用技術 |
|---|---|
| 程式語言 | Python 3.11 或 3.12、JavaScript |
| 語音模型與 API | Gemini 3.1 Flash Live Preview 提供即時語音對話及字幕。Gemini 3.1 Flash Lite 將上傳的錄音轉成文字（ASR）。 |
| 大型語言模型、智慧代理與 RAG | Gemini 3.1 Flash Lite 理解文字與圖片，搭配工具呼叫（Function Calling）及檢索增強生成（RAG）。食譜檢索使用 TF-IDF 和食材比對，可選用雲端向量模型。 |
| 使用者介面 | Gradio 5、FastAPI、WebSocket |
| 其他工具 | SQLite 儲存庫存，OpenCC 轉換繁體中文，Pillow 處理圖片。 |
| 執行環境 | Windows 或 Google Colab。使用 Gemini 功能需連網。 |

### 最難的技術問題

語音辨識只要聽錯一個數字，就可能改變下一餐的建議。[即時語音工具](Windows_Local/sound.py)收到指令後，[Python](Windows_Local/engine.py) 先檢查食材、單位與異動後的餘額，再顯示提案。若冰箱只有兩顆雞蛋，卻要求扣掉四顆，系統會阻止扣除並請我重新指定數量。使用者確認時，程式會再次核對庫存版本，並在同一筆 SQLite 交易中儲存餘額與異動紀錄。

## 4. 執行成果

- **已驗證的功能**　29 項離線測試全部通過。當庫存有三顆雞蛋與兩顆番茄時，系統推薦番茄炒蛋，並指出番茄蛋麵還缺麵條。
- **目前限制**　食材名稱符合不代表份量足夠兩人食用。若語音辨識出合理但錯誤的數量，仍需使用者核對。
- **速度**　讀取 SQLite 並排序 50 道食譜約需 2 毫秒，為本機測試環境暖機後 100 次的中位數，未啟用雲端向量檢索。這項數據不含瀏覽器、網路與模型回應時間，尚未量測即時語音的完整延遲。
- **下一步**　依用餐人數換算食材需求量，並標示無法直接換算的單位。

## 5. 執行方式

<details>
<summary>Windows 安裝、Colab 執行與離線測試</summary>

**Windows**　準備 Python 3.11 或 3.12，在專案根目錄開啟 PowerShell。若已使用 Conda，請先啟用自己的環境。

```powershell
cd .\Windows_Local
.\setup.bat
notepad .env
.\start.bat
```

安裝程式會建立虛擬環境。若沒有 `.env`，程式會從 [.env.example](Windows_Local/.env.example) 複製設定範本。請在記事本填入自己的 `GEMINI_API_KEY`，儲存關閉後再啟動。開啟[小冰首頁](http://127.0.0.1:7870/)，使用即時語音時允許麥克風存取。

**無金鑰試用**　先輸入「新增三顆雞蛋、兩顆番茄」，再輸入「雞蛋改成五顆」。按「確認變更」後輸入「扣掉兩顆雞蛋」，再次確認並按「查看冰箱」。若要執行離線測試，在 `Windows_Local` 目錄輸入 `.\.venv\Scripts\python.exe -m unittest discover -s tests`。

**Colab**　將[筆記本](Colab/SmartFridge_AI_Full.ipynb)上傳至 [Colab](https://colab.research.google.com/)，在「密鑰」新增 `GEMINI_API_KEY` 並授予筆記本存取權。依序執行第 2 至 5 格，點選「開啟小冰」。若代理連線無法使用即時語音，可改用 Windows 測試。結束執行階段前請備份資料庫。

**隱私提醒**　請使用範例資料，並以單一瀏覽器分頁操作。選取錄音後，系統會立即送至 Google 轉錄。雲端請求可能包含照片、語音、訊息及庫存。請勿將 `.env`、私人錄音或資料庫上傳至 GitHub。

</details>

## 6. 使用的 AI 開發工具

我使用 ChatGPT 和 Codex 協助規劃、撰寫程式、除錯、測試與整理文件，並使用 OpenAI 語音工具產生英文旁白。應用程式執行時使用 Gemini 處理多模態互動。

## 7. 參考資料與致謝

- **課程範例**　[授課老師的 GitHub](https://github.com/dr-chenglung) 提供的悅來餐廳語音客服範例啟發了工具呼叫流程。
- **模型與服務**　[Gemini Live API](https://ai.google.dev/gemini-api/docs/live)、[Function Calling](https://ai.google.dev/gemini-api/docs/function-calling)、[Google AI Studio](https://aistudio.google.com/)。
- **軟體套件**　[Gradio](https://www.gradio.app/)、[FastAPI](https://fastapi.tiangolo.com/)、[SQLite](https://www.sqlite.org/)、[OpenCC](https://pypi.org/project/opencc-python-reimplemented/)、[Pillow](https://python-pillow.org/)。
- **資料與影音**　專案內的 [50 道範例食譜](Windows_Local/knowledge/recipes.json)、示範庫存、實際操作截圖及系統架構圖。影片保留使用者錄音，搭配合成旁白及 Gemini Live 回覆。另見[來源說明](docs/參考資料與授權.md)與[授權條款](LICENSE)。
