# Agent Loop：真實模型與本機查詢

這支程式會實際呼叫 OpenAI Responses API。通用 loop 會收到兩個 callback
（回呼函式）：一個負責取得模型的下一次回應，另一個負責執行模型提出的
操作。OpenAI adapter 和本機食物櫃查詢都放在 loop 外面。

模型只能使用一個唯讀函式：查詢範例食物櫃中記錄的牛奶數量。Python 會讀取
記憶體中的固定資料，再把結果傳給模型。程式不會連接食物櫃服務，也不會
修改購物清單。

## 需求

- Python 3.10 或更新版本
- 可使用指定模型的 OpenAI API key
- 網路連線
- API 呼叫可能依 token 用量收費；一次執行可能呼叫模型多次。請查看[目前價格](https://developers.openai.com/api/docs/pricing)。

## 安裝

在此目錄建立並啟用虛擬環境，再安裝固定版本的套件：

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Windows PowerShell 請使用 `py -3 -m venv .venv`，再執行
`.venv\Scripts\Activate.ps1`，然後安裝套件。

## 設定並執行

將你自己的 key 設為環境變數，不要寫進程式碼：

```bash
export OPENAI_API_KEY="YOUR_API_KEY"
python agent_loop.py
```

Windows PowerShell：

```powershell
$env:OPENAI_API_KEY = "YOUR_API_KEY"
python agent_loop.py
```

程式會詢問是否需要買牛奶。模型可能會要求查詢本機食物櫃，Python 傳回固定
數量後，模型再產生最終回答。實際措辭可能不同。如果模型沒有提出查詢，或在
3 次請求內沒有完成，程式可能直接回傳其他回答，或顯示尚未完成的錯誤。

## 不用 API key 也能驗證

單元測試會以預先準備的回應取代 Responses client，不會連接 API、要求 key 或
產生 token 費用。

```bash
python -m unittest -v
```

測試會確認工具結果連同 call ID 傳給下一次模型請求、最終回答會直接結束而不
執行工具、不認識的工具會被拒絕，以及 loop 會在請求上限停止。

## 限制

- 食物櫃資料是固定的教學資料，不是真實庫存。
- 模型是否提出函式請求及最後措辭可能改變。測試確認的是應用程式流程，不是
  即時模型推論或回答品質。
- OpenAI SDK、Responses API 項目、函式格式和續接 ID 都是供應商特定的寫法。
  其他供應商可能使用不同格式，或在自己的服務上執行某些工具。
- 請求上限只是簡化的停止條件，不是完整的正式環境政策。本例沒有加入重試、
  持續對話、會改變外部狀態的工具或完整安全設計。
