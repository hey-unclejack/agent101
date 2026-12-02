# 求職 Agent 整合範例

這個範例使用 OpenAI Responses API，以及查詢本機虛構職缺目錄的唯讀工具。
第一次模型請求會傳送你輸入的文字，並要求模型提出搜尋。接下來的請求會把符合條件
的職缺以 JSON 傳給 OpenAI。職缺目錄和 `shortlist.json` 儲存在你的電腦上。
Agent 結束後，你選擇的職缺和確認回覆也由本機程式處理。請使用不含個人資料的
範例請求。

## 需求

- Python 3.10 或更新版本
- 可使用範例所列模型的 OpenAI API key
- 執行即時模型請求需要網路
- 即時請求可能依 token 用量計費

`openai` SDK 固定使用 3.60.0，與第 6 章相同。執行即時請求前，請查看目前的
[模型文件](https://developers.openai.com/api/docs/models/gpt-5.4-mini) 和
[價格](https://developers.openai.com/api/docs/pricing)。

## 安裝

從[範例目錄](https://github.com/hey-unclejack/agent101/tree/main/docs/agent-notes/20-integrated-agent-capstone/example)
取得 [`capstone.py`](capstone.py)、[`requirements.txt`](requirements.txt) 和
[`test_capstone.py`](test_capstone.py)，存到同一個資料夾。在該資料夾開啟
終端機，建立虛擬環境，再安裝套件。

macOS 或 Linux：

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Windows PowerShell：

```powershell
py -3 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## 設定並執行

在 shell 設定 key。請使用自己的 key；不要寫進程式碼或提交到 Git。

macOS 或 Linux：

```bash
export OPENAI_API_KEY="YOUR_API_KEY"
.venv/bin/python capstone.py
```

Windows PowerShell：

```powershell
$env:OPENAI_API_KEY = "YOUR_API_KEY"
.venv\Scripts\python.exe capstone.py
```

輸入例如「找出台北的兼職工作」，或直接按 Enter 使用預設請求。模型第一次回覆
必須要求搜尋。程式查詢本機目錄後，會把符合條件的職缺傳給模型。接著模型可以
回答，或再要求一次搜尋。一次成功的執行至少需要兩次模型請求，loop 最多送出四次。

程式會顯示搜尋結果的 ID 和班別欄位。輸入其中一個 ID 後，還要在確認提示中輸入
`y` 才會儲存。直接按 Enter 可略過儲存。輸入未知或未顯示的 ID 會被拒絕，不會寫入檔案。

回答文字可能不同。3 筆虛構職缺來自本機目錄。若職缺沒有列出班別，程式會保留為
未知，模型也應回答班別未知。

## 不呼叫模型也能驗證

執行固定結果的測試：

```bash
python3 -m unittest -v
```

測試使用預先準備的模型回合、模擬的 API client 和暫存檔案，檢查搜尋條件、
拒絕未知工具或參數、請求上限，以及只搜尋一次時每個 API 請求送出哪些資料。
測試也會確認 ID 無效或使用者拒絕時不建立 shortlist。核准測試只會寫入暫存
資料夾。測試不需要 key、網路或 API 額度。

## 限制

- 職缺是本機虛構資料，不代表目前有這些工作。
- 模型可能選錯搜尋條件，或錯述欄位。請對照程式顯示的職缺資料；
  測試不會評分即時模型品質。
- shortlist 是本機 JSON 檔。終端機中的確認只是教學示範，不是身分驗證或正式授權
  系統。
- 程式不會聯絡雇主或提交求職申請。
- Provider adapter 使用 OpenAI Responses API。其他供應商處理工具呼叫和延續回合的
  方式可能不同。
