# Agent Loop：本機模擬範例

這個不需額外套件的程式展示可重用的應用程式端循環。循環會收到兩個
callback：一個負責取得下一次模型回應，另一個負責執行收到的操作。查詢
食物櫃與預先寫好的模型回應都在示範 adapter 中，可以替換，不是循環本身
的一部分。

模型回應是預先寫好的，讓每次執行結果一致。Python 循環與本機函式確實會
執行，但這不是即時 LLM 推論。

## 需求

- Python 3.10 或更新版本
- 不需安裝套件、帳號、API key 或網路連線

## 執行

在此目錄執行：

```bash
python3 agent_loop.py
```

預期輸出：

```text
Question: Should I buy milk?
Milk: 0 cartons left. Add milk to the shopping list.
```

## 驗證

執行標準函式庫測試：

```bash
python3 -m unittest -v
```

測試會確認：(1) 循環能處理與食物櫃無關的工具、(2) 工具結果會傳給下一次模型
回應、(3) 模型一直不結束時會在回合上限停止，以及 (4) 食物櫃 adapter 會拒絕
不認識的工具名稱。

如果模型始終沒有回傳最終答案，循環會引發 `RuntimeError`，訊息為
`Stopped before a final answer.`，不會假裝回傳正常答案。

## 限制

- 模型回應是預先寫好的；這無法展示 LLM 如何選擇操作或理解結果。
- 範例使用的 response dictionary 是簡化的教學協定，不是模型供應商的 API 格式。
- 食物櫃資料固定在記憶體中，不是真實購物清單。
- 回合上限只是其中一種停止條件，不是完整的正式環境政策。
- 由供應商代為執行的工具可能使用不同流程。
