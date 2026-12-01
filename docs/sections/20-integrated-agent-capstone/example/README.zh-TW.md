# 求職 Agent 整合範例

這個範例把一次真實的模型請求，接到本機虛構職缺目錄的唯讀搜尋工具。
Agent 結束後，程式會讓你選擇畫面上列出的職缺，並在將職缺 ID 寫入
`shortlist.json` 前先詢問你。模型沒有寫入工具。

## 需求

- Python 3.10 或更新版本
- 可使用範例所列模型的 OpenAI API key
- 執行即時模型請求需要網路
- 即時請求可能依 token 用量計費

`openai` SDK 固定使用 3.60.0，與第 6 章相同。執行即時請求前，請查看目前的
[模型文件](https://developers.openai.com/api/docs/models/gpt-5.4-mini) 和
[價格](https://developers.openai.com/api/docs/pricing)。

## 安裝

在此資料夾建立虛擬環境並安裝依賴套件。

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

輸入例如「找出台北的兼職工作」。模型可以要求本機搜尋工具尋找符合條件的虛構
職缺，接著產生摘要。程式會顯示搜尋結果的 ID 和班別欄位。輸入其中一個 ID
後，還要在確認提示中輸入 `y` 才會儲存。直接按 Enter 可略過。輸入未知或沒有
出現在搜尋結果中的 ID 會被拒絕，不會寫入檔案。

回答文字可能不同。本機目錄有 3 筆虛構職缺，不會連接任何求職網站。若職缺沒有
列出班別，程式保留為未知，不應將它說成確定是日班。

## 不呼叫模型也能驗證

執行固定結果的測試：

```bash
python3 -m unittest -v
```

測試使用預先準備的模型回合和暫存檔案，檢查搜尋條件、拒絕未知工具或參數、把
工具結果傳回下一次模型請求、請求上限，以及 ID 無效或使用者拒絕時不建立
shortlist。核准測試只會寫入暫存資料夾。測試不需要 key、網路或 API 額度。

## 限制

- 職缺是本機虛構資料，不代表目前有這些工作。
- 模型可能不搜尋、使用不適當的文字，或錯述欄位。請對照程式顯示的職缺資料；
  測試不會評分即時模型品質。
- shortlist 是本機 JSON 檔。終端機中的確認只是教學示範，不是身分驗證或正式授權
  系統。
- 程式不會聯絡雇主或提交求職申請。
- Provider adapter 使用 OpenAI Responses API。其他供應商處理工具呼叫和延續回合的
  方式可能不同。
