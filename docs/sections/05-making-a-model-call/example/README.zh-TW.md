# Making a Model Call：實際呼叫一次模型

這個範例會把一段文字送到 OpenAI 的 Responses API，並印出模型產生的文字。
它會實際呼叫模型，不是預先寫好的回覆；每次產生的句子可能不同。

## 需求

- Python 3.10 或更新版本
- 有權限使用指定模型的 OpenAI API key
- 網路連線；實際呼叫可能依 token 用量產生費用

`requirements.txt` 將 `openai` SDK 固定在 3.60.0 版。

## 安裝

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

## 設定

在終端機設定 API key。不要把真正的 key 貼進程式碼或提交到 Git。

macOS 或 Linux：

```bash
export OPENAI_API_KEY="your_api_key_here"
```

Windows PowerShell：

```powershell
$env:OPENAI_API_KEY = "your_api_key_here"
```

## 執行

macOS 或 Linux：

```bash
.venv/bin/python call_model.py
```

Windows PowerShell：

```powershell
.venv\Scripts\python.exe call_model.py
```

預期結果：程式會為範例職缺印出簡短摘要，例如：

```text
- Customer Support Associate at Northstar Books in Taipei.
- The job involves answering customer questions and updating account records.
- It asks for clear writing and lists a deadline of 2027-12-15.
```

這段文字由模型即時產生，每次措辭可能不同。

## 不呼叫 API 的檢查方式

執行使用 mock 的單元測試：

```bash
python3 -m unittest -v
```

測試會確認 prompt 和模型名稱有送到 SDK 呼叫，並且產生的文字有傳回呼叫端。
測試不會連線到 API、不需要 key，也不會產生費用。

## 限制

- 這是 OpenAI 專用的單次 API 呼叫；其他供應商使用不同的用戶端和請求格式。
- 程式不會保留先前訊息、呼叫工具或對回覆採取行動。
- 模型可能產生錯誤或不適合使用的文字，請先檢查再採用。
- 範例職缺是虛構的。未經適當授權，不要送出私人求職資料或個人資料。
- API 權限、模型供應情況和價格都可能改變。正式呼叫前請查看官方[模型頁面](https://developers.openai.com/api/docs/models/gpt-5.4-mini)和[價格頁面](https://developers.openai.com/api/docs/pricing)。
