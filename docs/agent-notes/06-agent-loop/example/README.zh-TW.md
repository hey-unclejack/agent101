# Agent Loop：搜尋收藏職缺

這支程式會實際呼叫 OpenAI Responses API。共用的 loop 會連接模型回應和一項唯讀搜尋；搜尋內容是少量虛構的收藏職缺。模型可能會要求搜尋，Python 執行查詢後，會把符合的職稱、公司和地點交回模型。

第 5 章的 Northstar Books 職缺是其中一筆範例資料。程式查詢本機資料，並顯示模型的回答。

## 需求

- Python 3.10 或更新版本
- 可使用指定模型的 OpenAI API key
- 網路連線
- API 呼叫可能依 token 用量收費；一次執行可能提出多個請求。請查看[目前價格](https://developers.openai.com/api/docs/pricing)。

`requirements.txt` 固定了 `openai` 套件版本。

## 安裝

從[範例目錄](https://github.com/hey-unclejack/agent101/tree/main/docs/agent-notes/06-agent-loop/example)
取得 [`agent_loop.py`](agent_loop.py)、[`requirements.txt`](requirements.txt)
和 [`test_agent_loop.py`](test_agent_loop.py)，存到同一個資料夾。在該資料夾開啟
終端機，建立並啟用虛擬環境，再安裝套件。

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

模型會收到任務：找出收藏的 Customer Support Associate 職缺，並回答公司和地點。如果模型要求搜尋，應用程式就會傳回符合的虛構資料。實際措辭可能不同；如果模型沒有在 3 次請求內完成，程式會停止並回報錯誤。

## 不用 API key 也能驗證

在此目錄執行測試：

```bash
python -m unittest -v
```

測試會用預先準備的回應取代 API client，確認搜尋結果會傳給下一次請求、最終答案會結束 loop、不認得的工具和錯誤的搜尋參數會被拒絕，以及請求上限有效。測試不會連接 API，也不會產生費用。

## 限制

- 兩筆收藏職缺都是固定的虛構資料；本程式不是即時求職服務。
- 模型可能跳過搜尋、選錯工具或錯誤描述結果。測試檢查應用程式流程，不代表即時模型品質。
- OpenAI SDK、Responses API 欄位、函式格式和續接方式都屬於供應商特定設計。其他服務可能使用不同格式或執行方式。
- 請求上限只是簡單的停止條件，不是完整的正式環境政策。本例沒有重試、持續對話、送出求職申請或完整權限設計。
