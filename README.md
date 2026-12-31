# SmartFridge AI – A Multimodal Voice Assistant with Function Calling and RAG

**English** | [繁體中文](README.zh-TW.md)

> SmartFridge AI helps home cooks track what they buy and use, then find dinner ideas by speaking, typing or sharing a fridge photo.

**F115119130 梁翊萱** · Xiao Bing (小冰)

## Demo Video

[![Watch the SmartFridge AI demo](https://img.youtube.com/vi/HZSuf9bm9mE/hqdefault.jpg)](https://youtu.be/HZSuf9bm9mE)

[Watch on YouTube (3 min 30 s)](https://youtu.be/HZSuf9bm9mE)

English narration and subtitles accompany real Mandarin conversations. The narration and assistant voice are synthetic.

[0:20 AI models](https://youtu.be/HZSuf9bm9mE?t=20) · [0:35 Function calling](https://youtu.be/HZSuf9bm9mE?t=35) · [0:47 Inventory checks](https://youtu.be/HZSuf9bm9mE?t=47) · [1:19 Recipe retrieval](https://youtu.be/HZSuf9bm9mE?t=79) · [1:35 Live voice](https://youtu.be/HZSuf9bm9mE?t=95) · [2:43 Inventory history](https://youtu.be/HZSuf9bm9mE?t=163) · [2:59 Speech to text](https://youtu.be/HZSuf9bm9mE?t=179) · [3:09 Photo recognition](https://youtu.be/HZSuf9bm9mE?t=189)

## Screenshots

| Live voice | Preventing an invalid deduction |
|---|---|
| ![The microphone is active and Xiao Bing is listening](images/live_voice.png) | ![Xiao Bing asks for a smaller deduction because only two eggs are available](images/error_prevention.png) |
| Start a call and speak when Xiao Bing is listening. | “Use four eggs.” With only two available, Xiao Bing asks how many to use instead. |

### What happened behind the scenes?

In a separate session, `get_inventory` returned an empty fridge. Then `propose_inventory` proposed adding two eggs. The log shows `written: false` and `status: pending_confirmation`. The user can still correct or cancel the proposal.

![Live tool log showing an empty inventory and a pending proposal to add two eggs](images/tool_calling.png)

<details>
<summary>Upload a recording and edit the transcript</summary>

| Select a recording | Check the transcript before sending |
|---|---|
| ![Audio file picker](images/audio_upload.png) | ![The transcript appears in the message field for review](images/speech_to_text.png) |

The recording mentions buying fresh milk and finishing yesterday’s tofu. The transcript is editable. Transcription alone does not change the inventory.

</details>

<details>
<summary>Identify ingredients in a fridge photo</summary>

| Attach a photo | Review the assistant’s suggestions |
|---|---|
| ![A fridge photo attached to the chat](images/image_upload.png) | ![The assistant identifies vegetables and estimates about four eggs](images/image_recognition.png) |

Xiao Bing estimates about four eggs and suggests a vegetable omelet. The estimate does not replace the saved count.

</details>

<details>
<summary>Check a confirmed batch in the inventory history</summary>

![One batch with an egg and a portion of tofu, both changing from zero to one](images/inventory_history.png)

This example shows two items confirmed together. The history records the time and the balance before and after each change.

</details>

<details>
<summary>Correct a quantity and find dinner ideas</summary>

| Review a batch | Check dinner options | Verify saved changes |
|---|---|---|
| ![Proposed addition of three eggs and two tomatoes](images/review.png) | ![Dinner suggestions after using two eggs](images/dinner.png) | ![Confirmed inventory changes grouped by batch](images/history.png) |

Why do the first two screenshots show **three eggs**? The first count is a draft. I corrected it to five before saving, then used two. The second count is what remains.

</details>

## 1. The Problem and Who It Is For

| | |
|---|---|
| The situation | Someone is making dinner and has both hands busy. |
| Who uses it | Students and home cooks who keep their own grocery records. |
| The problem today | A receipt shows what I bought but leaves out what I used for breakfast. |
| My goal | Let me record what I used and ask what to cook in one conversation. |
| Its strengths | I can correct a spoken quantity before saving and check the result in the inventory history. |

## 2. What It Does

- Talk to Xiao Bing in Mandarin or upload a recording and edit the transcript.
- Attach a fridge photo and ask which ingredients the assistant recognizes.
- Add several items at once, correct quantities or deduct ingredients after cooking.
- Find recipes using saved ingredients and see what is missing.
- Search confirmed changes by ingredient, date or action.

## 3. How It Works

### System architecture

![How voice, text and photos reach Python tools, recipe search and SQLite](images/architecture.png)

Gradio sends messages to a local Python server, which handles clear inventory commands directly. Gemini Live can request a tool through a WebSocket, and Python returns the tool result to the model. For recipe questions, Python ranks 50 local recipes and can send the top three to Gemini as context for its answer. Only a click on **確認變更** (Confirm changes) saves a proposed update.

### Technologies and frameworks

| | What I used |
|---|---|
| Language | Python 3.11 or 3.12, JavaScript |
| Speech models and APIs | Gemini 3.1 Flash Live Preview for real-time speech and captions. Gemini 3.1 Flash Lite for uploaded audio transcription (ASR). |
| LLM, agent or RAG | Gemini 3.1 Flash Lite for text and images, function calling, and retrieval-augmented generation (RAG) with TF-IDF and ingredient matching. Cloud embeddings are optional. |
| User interface | Gradio 5, FastAPI and WebSockets |
| Other libraries and tools | SQLite, OpenCC for Traditional Chinese, Pillow |
| Where it runs | Windows or Google Colab. Gemini features require internet access. |

### The hardest part

A misheard number can change the next dinner suggestion. When the [live tool](Windows_Local/sound.py) receives a request, [Python](Windows_Local/engine.py) checks the item, unit and resulting balance before showing a proposal. If I ask to use four eggs when only two remain, the app blocks the deduction and asks me to revise the quantity. On confirmation, Python checks the inventory version again and saves the balance and history in one SQLite transaction.

## 4. Results

- **What works well:** All 29 offline tests passed. With three eggs and two tomatoes, the app suggested tomato scrambled eggs and flagged missing noodles for tomato egg noodles.
- **Limitations:** Matching ingredient names cannot tell whether I have enough for two servings. A plausible but misheard number still needs human review.
- **Speed:** Reading SQLite and ranking 50 recipes took about 2 ms locally (median of 100 runs after warm-up, embeddings off). This excludes the browser, network and model. Live voice latency has not been benchmarked.
- **Next step:** Compare recipe quantities with the requested serving size and flag uncertain units.

## 5. How to Run It

<details>
<summary>Windows setup, Colab and offline tests</summary>

**Windows** — Open PowerShell at the repository root with Python 3.11 or 3.12 available. If you already use Conda, activate your environment first.

```powershell
cd .\Windows_Local
.\setup.bat
notepad .env
.\start.bat
```

Setup creates a virtual environment and copies [.env.example](Windows_Local/.env.example) if needed. Set `GEMINI_API_KEY` in `.env`, save and close Notepad, then start the app. Open [Xiao Bing](http://127.0.0.1:7870/) and allow microphone access for live voice.

**Try it without a key:** Type `新增三顆雞蛋、兩顆番茄`, then `雞蛋改成五顆`. Click **確認變更**, type `扣掉兩顆雞蛋` and confirm again. Click **查看冰箱** to check the balance. Run the offline tests from `Windows_Local` with `.\.venv\Scripts\python.exe -m unittest discover -s tests`.

**Colab** — Upload [the notebook](Colab/SmartFridge_AI_Full.ipynb) to [Colab](https://colab.research.google.com/), add `GEMINI_API_KEY` to Secrets, grant notebook access and run cells 2–5. Open the app link. If live audio fails through the proxy, try Windows. Back up the database before ending the runtime.

**Privacy:** Use sample data in a single browser tab. Selecting a recording immediately sends it to Google for transcription. Cloud requests may include photos, audio, messages and inventory. Never commit `.env`, private recordings or databases.

</details>

## 6. AI Tools Used

I used ChatGPT and Codex for planning, code, debugging, testing and documentation. OpenAI’s audio tools generated the English narration. Gemini powers the app’s multimodal interactions.

## 7. References and Credits

- **Course example:** [Instructor’s GitHub](https://github.com/dr-chenglung). The Yuelai Restaurant voice assistant inspired the tool workflow.
- **Models and services:** [Gemini Live API](https://ai.google.dev/gemini-api/docs/live), [function calling](https://ai.google.dev/gemini-api/docs/function-calling), [Google AI Studio](https://aistudio.google.com/).
- **Software:** [Gradio](https://www.gradio.app/), [FastAPI](https://fastapi.tiangolo.com/), [SQLite](https://www.sqlite.org/), [OpenCC](https://pypi.org/project/opencc-python-reimplemented/), [Pillow](https://python-pillow.org/).
- **Data and media:** [50 sample recipes](Windows_Local/knowledge/recipes.json), sample groceries, app screenshots and a system diagram from this project. The demo combines recorded user speech with synthetic narration and Gemini Live replies. [Credits](docs/參考資料與授權.md) and [license](LICENSE).
