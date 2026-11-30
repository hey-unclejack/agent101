# Agent Loop

*Uncle Jack 的 Agent 筆記 · 更新於 2026-11-30 · 約 8 分鐘*

我可以問自己要不要買牛奶，但模型看不到家裡還剩多少。它可以請應用程式查詢
紀錄；應用程式執行查詢、傳回結果，模型再根據結果完成回答。

這多出來的一趟，就是 **Agent Loop** 的作用：應用程式和模型輪流處理，直到模型
有了答案，或應用程式停止這次執行。模型提出操作請求，只代表它提出一個要求。
實際工作仍要由 Python 或應用程式的其他部分執行。

```mermaid
sequenceDiagram
    %% visual-id: agent-loop-handoff
    accTitle: 應用程式將查詢結果傳回模型
    accDescr: 使用者問應用程式是否需要買牛奶。應用程式先向模型提出請求。如果模型要求查詢食物櫃，而且請求上限允許再呼叫一次模型，應用程式就讀取本機紀錄，再把結果隨後續請求傳回模型。這個互動可以重複。如果模型在上限內傳回最終文字，應用程式就顯示答案；如果先達到上限，應用程式會說明尚未取得最終答案。
    actor Person as 使用者
    participant App as 應用程式
    participant Model as 模型
    Person->>App: 詢問是否要買牛奶
    App->>Model: 傳送問題
    loop 收到操作請求且尚有額度
        Model-->>App: 要求查詢食物櫃
        App->>App: 讀取本機食物櫃紀錄
        App->>Model: 傳回結果並提出後續請求
    end
    alt 上限內收到最終文字
        Model-->>App: 傳回最終答案
        App-->>Person: 顯示答案
    else 先達到請求上限
        App-->>Person: 說明尚未取得最終答案
    end
```

如果模型已經有足夠資訊，loop 可能不需要查詢就結束。如果它請應用程式查一件事，
就能把查到的結果用在回答裡。應用程式只提供願意執行的操作；模型本身無法直接
查看家裡的食物櫃。

當答案需要請求以外的資訊時，這種互動就有幫助，例如最新紀錄或本機檔案。但它會
多一次模型請求，也可能增加延遲或費用。loop 不會讓紀錄自動變準確，也無法保證
模型正確理解結果。如果請求裡已經有需要的資訊，通常一次模型呼叫就夠了。

<!-- lesson-layer: plain -->

## 請求不是實際操作

第 5 章中，一次請求會產生一次回答。Agent Loop 多了一個交接：模型可以傳回一個
結構化的**工具請求**，也就是請應用程式執行某項具名操作的訊息。應用程式會判斷
自己是否認得這項請求，再執行自己的程式碼並傳回結果。接著模型可以再次回應。

OpenAI 與 Anthropic 的 API 文件都呈現這種呼叫與回傳流程，但訊息格式各有不同。OpenAI
說明，function call 是一段多步驟互動，由應用程式執行函式並回傳結果。Anthropic
也說明相同的用戶端執行方式，只是使用不同的區塊名稱。共通的是交接方式；請求欄位
則是供應商特定的格式。
[OpenAI Function calling](https://developers.openai.com/api/docs/guides/function-calling)、
[Anthropic How tool use works](https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works)

<!-- lesson-layer: advanced -->

## 讓 loop 與食物櫃分開

loop 不該需要知道什麼是食物櫃，也不該知道接上哪家模型。我會傳入兩個 callback
（回呼函式）：`ask_model` 取得下一次模型回應；`execute_tool` 執行收到的操作。
loop 收到的是簡化過的模型回應格式，供應商專屬的識別資料留在 adapter 裡。

第一部分定義操作請求和模型回應。`state` 對 loop 來說是不透明的資料：它會攜帶所選
供應商需要的續接標記，但 loop 不會解讀供應商格式。

```python
--8<-- "sections/06-agent-loop/example/agent_loop.py:turn-types"
```

接著，可重用的核心會要求一個模型回應。如果裡面有工具請求，loop 就把它交給提供的
執行函式，再帶著結果詢問模型。若回應已有最終文字，就直接傳回。請求上限可避免
模型持續要求操作、讓 loop 永遠跑下去；若達到上限仍沒有最終答案，程式會回報錯誤，
不會編造答案。

```python
--8<-- "sections/06-agent-loop/example/agent_loop.py:agent-loop"
```

## 接上真實模型和一項本機操作

我沿用第 5 章使用的 OpenAI Python SDK 和 GPT-5.4 mini 固定版本。這只是其中一種
供應商 adapter，並不是所有模型都共用的介面。Responses API 可能傳回一個類型為
`function_call` 的項目。這個項目描述操作請求，本身不會執行 Python 函式。
[OpenAI Function calling](https://developers.openai.com/api/docs/guides/function-calling)

第一次請求會送出任務和一項函式說明。收到請求後，adapter 會把供應商項目轉成簡化的
`ToolCall`。Python 執行操作之後，adapter 會把結果放進 `function_call_output` 項目，
並用 `call_id` 對應原本的請求。後續請求則透過前一個 `response_id` 設定
`previous_response_id`。這些欄位屬於這家 API；其他供應商會有自己的續接方式和結果格式。
[Responses API 對話狀態](https://developers.openai.com/api/docs/guides/conversation-state)

```python
--8<-- "sections/06-agent-loop/example/agent_loop.py:openai-adapter"
```

這個範例只提供一項唯讀的食物櫃查詢。執行函式只接受認得的函式名稱，並讀取記憶體中
固定的資料。它不會修改購物清單，也不會連接真實食物櫃。模型傳來的參數仍然是輸入，
所以應用程式會檢查函式名稱，而不會照著任意名稱執行。第 7 章會深入說明工具格式設計、
更多驗證、會改變外部狀態的操作和權限。

```python
--8<-- "sections/06-agent-loop/example/agent_loop.py:pantry-adapter"
```

這些部分組成一支可以執行的程式。adapter 也設定
`parallel_tool_calls=False`，讓這個 OpenAI 範例每次模型回應最多處理一項函式請求。
這樣能讓交接保持精簡；多項呼叫與執行順序留到下一章。loop 可能呼叫模型好幾次，
程式最多提出三次模型請求。執行前請確認模型權限和[目前 API 價格](https://developers.openai.com/api/docs/pricing)。
[GPT-5.4 mini 模型頁面](https://developers.openai.com/api/docs/models/gpt-5.4-mini)

```python
--8<-- "sections/06-agent-loop/example/agent_loop.py:complete-program"
```

範例需要 Python 3.10 或更新版本，以及 `openai==3.60.0`。請依照
[範例說明](example/README.zh-TW.md) 安裝並執行；key 應放在
`OPENAI_API_KEY` 環境變數，不要寫進程式碼。單元測試使用預先準備的模型回應，不會
呼叫 API，也不會產生費用。它能檢查應用程式交接流程，無法證明真實模型一定會呼叫
工具或給出正確答案。[OpenAI Python SDK v3.60.0](https://github.com/openai/openai-python/releases/tag/v3.60.0)，
檢視日期：2026-11-30。

我也參考 shareAI-lab 的 [Agent Loop 範例](https://github.com/shareAI-lab/learn-claude-code/blob/main/s01_agent_loop/code.py)：
詢問模型、處理工具請求、傳回結果，再次詢問。那支可執行的 coding Agent 範例把 loop
接到特定供應商和 Bash。這裡則把 loop 核心、供應商 adapter 和本機操作分開，讓讀者看出
循環中哪些部分可以重用。參考資料檢視日期：2026-11-30。

可重用的概念很簡單：**模型可以提出操作請求；應用程式負責執行、回傳結果，並決定何時停止。**

## 參考資料

- OpenAI，[Function calling](https://developers.openai.com/api/docs/guides/function-calling)，檢視日期：2026-11-30。
- OpenAI，[Conversation state](https://developers.openai.com/api/docs/guides/conversation-state)，檢視日期：2026-11-30。
- OpenAI，[GPT-5.4 mini model](https://developers.openai.com/api/docs/models/gpt-5.4-mini)，檢視日期：2026-11-30。
- OpenAI，[`openai-python` v3.60.0](https://github.com/openai/openai-python/releases/tag/v3.60.0)，發布於 2026-11-26；檢視日期：2026-11-30。
- Anthropic，[How tool use works](https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works)，檢視日期：2026-11-30。
- shareAI-lab，[`s01_agent_loop/code.py`](https://github.com/shareAI-lab/learn-claude-code/blob/main/s01_agent_loop/code.py)，檢視日期：2026-11-30。
