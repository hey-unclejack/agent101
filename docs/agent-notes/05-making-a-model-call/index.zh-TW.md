# 呼叫一次模型

*Uncle Jack 的 Agent 筆記 · 更新於 2026-12-01 · 約 6 分鐘*

我正在幫朋友看一則虛構職缺。模型可以一次把職缺內容整理成簡短、白話的摘要。
它不必查外部資料或採取行動，只要收到職缺內容和摘要要求。送給模型的文字和要求，
稱為 **prompt（提示詞）**。

這個例子能幫我分清楚「呼叫一次模型」和 Agent 的差別。應用程式把文字送給模型，
再收到模型產生的文字。收到回覆後，仍然是人或應用程式決定接下來要做什麼。

```mermaid
sequenceDiagram
    %% visual-id: single-model-call-sequence
    accTitle: 對語言模型提出一次請求並收到文字回覆
    accDescr: 使用者請應用程式摘要一則範例職缺。應用程式把一段文字 prompt 傳給代管模型的服務。服務將生成的文字傳回應用程式，再由應用程式顯示給使用者檢查。模型不會呼叫工具，也不會代替使用者送出求職申請。
    actor Person as 使用者
    participant App as 應用程式
    participant Model as 代管模型
    Person->>App: 請模型用白話整理職缺
    App->>Model: 傳送 prompt
    Model-->>App: 傳回生成的文字
    App-->>Person: 顯示摘要，交由使用者檢查
```

負責連接的是應用程式。模型根據收到的內容產生回覆；在這個例子裡，它只收到一則職缺內容。
我仍然需要確認摘要是否忠實呈現職缺，再決定要不要採用。

這很像在聊天產品裡提問，不過這次是應用程式代替使用者送出請求，而不是使用者在聊天
視窗裡打字。應用程式決定要送出哪些文字，也決定如何處理收到的文字。由於程式只送出一段
prompt，模型看不到先前的聊天紀錄，除非應用程式也把紀錄放進這次請求。

呼叫一次模型適合用來草擬、改寫或解釋文字。但光靠這一次呼叫，模型不會搜尋其他職缺、
替我送出求職申請，也不會記得沒有附在這次請求裡的先前對話。這些事情都不只需要一個答案。
**模型可以整理職缺；接下來怎麼做，仍由應用程式和使用者決定。**

<!-- lesson-layer: plain -->

## 一次請求，一次回應

第 4 章把模型和負責連接它與產品的軟體區分開來。這裡先看最小的一次互動：應用程式把
一項請求送到模型服務，服務再把文字傳回來。

程式用來連接服務的方式稱為 **API**，也就是一套讓程式向其他服務提出要求的約定。**SDK**
則是輔助程式庫，讓開發者比較容易呼叫某家供應商的 API。寫程式時會需要這些名稱；但基本
互動仍然很單純：送出輸入，收到回應。

<!-- lesson-layer: advanced -->

## 把 prompt 送給真實模型

我會使用 OpenAI 的 Python SDK 和 Responses API，實際呼叫一次模型。這是其中一家供應商的
實作方式，並非所有模型都共用的介面。OpenAI 目前的 Python 快速入門範例使用
`client.responses.create(...)` 傳送 prompt，並用 `response.output_text` 取得回傳文字。以下範例
固定使用的 SDK 和模型版本列在文末；要換版本時，先查看連結中的官方文件。[OpenAI 的 Python 快速入門](https://developers.openai.com/api/docs/quickstart)

第一步是傳入模型名稱和 prompt：

```python
--8<-- "agent-notes/05-making-a-model-call/example/call_model.py:model-request"
```

SDK 會傳回一個 response 物件。這次只處理文字，所以程式從裡面讀取生成的文字：

```python
--8<-- "agent-notes/05-making-a-model-call/example/call_model.py:read-output"
```

完整程式把這些部分接起來。`ask_model` 把請求放在一個函式裡；`main` 建立 client，呼叫一次，
再印出結果。SDK 會從環境變數讀取 `OPENAI_API_KEY`，所以不用把 key 寫進程式碼。
[OpenAI 的 API key 使用指引](https://developers.openai.com/api/docs/guides/api-keys)

```python
--8<-- "agent-notes/05-making-a-model-call/example/call_model.py:complete-program"
```

請求使用固定版本的模型快照 `gpt-5.4-mini-2026-03-17`。模型供應情況可能改變，實際執行前
請查看[模型頁面](https://developers.openai.com/api/docs/models/gpt-5.4-mini)。API 可能依 token 用量
收費，也請先確認[目前價格](https://developers.openai.com/api/docs/pricing)。範例使用虛構文字；
沒有適當授權時，不要把私人求職資料送給服務。

如果 key、網路或模型權限有問題，請求也可能失敗。這個入門程式會讓 SDK 回報錯誤，還沒有
加入重試或復原處理。

請依照 [`example/`](example/README.zh-TW.md) 的說明安裝並執行。成功時會印出一段職缺摘要，
但實際措辭可能不同。[`test_call_model.py`](example/test_call_model.py) 裡的單元測試使用假的
client：它會確認程式送出了什麼 prompt 和模型名稱，以及回傳文字是否傳給呼叫端。它不會連接
API，也不能證明真實模型會如何回答。

這支程式只提出一次請求、收到一次回應，不會要求模型呼叫工具、重複互動，或送出求職申請。
下一章會在模型互動外加上 Agent Loop；再下一章會進一步說明工具使用。

## 參考資料

- OpenAI，[Developer quickstart](https://developers.openai.com/api/docs/quickstart)，檢視日期：2026-11-30。
- OpenAI，[Text generation](https://developers.openai.com/api/docs/guides/text?lang=python)，檢視日期：2026-11-30。
- OpenAI，[GPT-5.4 mini model](https://developers.openai.com/api/docs/models/gpt-5.4-mini)，檢視日期：2026-11-30。
- OpenAI，[API keys and service accounts](https://developers.openai.com/api/docs/guides/api-keys)，檢視日期：2026-11-30。
- OpenAI，[`openai-python` v3.60.0](https://github.com/openai/openai-python/releases/tag/v3.60.0)，發布於 2026-11-26；檢視日期：2026-11-30。
