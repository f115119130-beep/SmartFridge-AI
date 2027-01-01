# From a request to a checked result

[English report](../README.md) · [繁體中文報告](../README.zh-TW.md) · [Privacy](../PRIVACY.md)

Try this without an API key in an empty fridge. Type **新增兩顆雞蛋**, check the proposal, and click **確認變更**. Then type **扣掉四顆雞蛋**. Look for R04 in the activity panel. The balance stays at two. Open **入庫紀錄** to see the one confirmed batch.

![The app blocks a deduction of four eggs when only two remain](../images/rule-check.png)

## Which path ran?

```mermaid
flowchart TD
  A[User input] --> B{Live voice?}
  B -->|Yes| C[Gemini Live]
  B -->|No| D[Chat or reviewed transcript]
  D -->|Explicit change| E[Python validation]
  D -->|Photo or open question| F[Multimodal model with API key]
  D -->|Offline recipe query| G[Recipe search]
  C -->|propose_inventory| E
  C -->|get_inventory| H[Read stock]
  C -->|fridge| F
  F -->|recipes or missing| G
  F -->|inventory| H
  G --> I[Return results to caller]
  H --> I
  E -->|Invalid| J[Ask for correction]
  E -->|Valid| K[Review proposal]
  K -->|Click confirm| L[Check version and save stock with history]
  K -->|Cancel| M[Discard proposal]
```

A tool result goes back to the caller. For a Live tool call, the model can use that result in its spoken reply. Direct commands can run without a model. A conversation may involve zero or multiple calls.

| Channel | Tool | Argument | Result |
|---|---|---|---|
| Live | get_inventory | none | Current items and inventory version |
| Live | propose_inventory | request | Pending change or correction |
| Live | fridge | request | Cooking or food question passed to the assistant |
| Chat | inventory | query | Filtered stock. An empty query asks for all items |
| Chat | recipes | query | Ranked recipe candidates |
| Chat | missing | query | Missing ingredients and estimated portions for an exact title |

For example, a Live call can send `{"name":"propose_inventory","args":{"request":"新增兩顆雞蛋"}}`. A result with `written: false` and `status: pending_confirmation` means the user still needs to approve the proposal. These are illustrative fields. Open **AI 執行紀錄** for actual events and **系統與規則** for checks.

## Where to look in the code

- [Tool declarations](../Windows_Local/tool_schemas.py), [argument checks](../Windows_Local/tool_dispatcher.py), [Live session](../Windows_Local/sound.py), [chat tools](../Windows_Local/tools.py) and [prompts](../Windows_Local/prompts/).
- [Rules R01–R07](../Windows_Local/rules.py) describe names, quantities, compatible units, batch balances, confirmation, stale proposals and the database transaction. [Validation](../Windows_Local/validation.py) and [inventory code](../Windows_Local/engine.py) enforce checks.
- Try **推薦晚餐**. [Retrieval](../Windows_Local/rag.py) ranks [50 examples](../Windows_Local/knowledge/recipes.json). The score ranks matches. It is not a probability. [Portion checks](../Windows_Local/recipe_matcher.py) use approximate quantities for two people. A bottle has no known volume unless specified.

## 驗收方式

空庫存輸入「新增兩顆雞蛋」，先看提案，再按「確認變更」。接著輸入「扣掉四顆雞蛋」，右側應顯示 R04，庫存仍有兩顆，入庫紀錄只有一批。輸入「推薦晚餐」可查看食譜出處與排序。直接解析的指令和離線搜尋都不代表模型呼叫過工具。即時語音須另外連線測試。
