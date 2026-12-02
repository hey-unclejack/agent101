# Tool Use

*Uncle Jack 的 Agent 筆記 · 更新於 2026-12-01 · 約 7 分鐘*

上一章的求職小幫手已經能搜尋收藏職缺。現在我想問：「Northstar Books 的職缺什麼時候截止？」**工具（tool）**是模型可以提出請求的一項具名能力。這一章的範例由應用程式提供工作，並執行自己的程式碼。有些服務也提供由服務商在伺服器上執行的 hosted tools；它們有相近的請求與結果概念，但不會由應用程式端的 handler 執行。（[Anthropic，How tool use works](https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works)，查閱日期：2026-12-01。）

<!-- lesson-layer: plain -->

## 模型提出請求，應用程式負責執行

以本章這些由應用程式執行的工具為例，應用程式會提供一份簡短清單，告訴模型它能做哪些事：搜尋收藏職缺，或查詢某個職缺的申請期限。職缺地點會出現在搜尋結果中。模型會同時看到使用者的問題和這些可用工作，再提出適合的工作請求。

針對 Northstar Books 的問題，模型可能會請應用程式查詢「Customer Support Associate」的申請期限。這項請求本身並不會執行查詢。應用程式認出這項工作後，會在收藏清單中查詢，再將結果交回模型。模型接著就能用日期回答。

這個分工很容易被忽略：模型選擇並說明它要做哪件事；對於應用程式端的工具，實際工作由應用程式執行。若沒有對應的函式，工作名稱就只是一個標籤。模型不會直接打開收藏職缺清單。若使用 hosted tool，則由服務商執行操作；應用程式仍可以決定要啟用哪些服務商工具。

當答案取決於應用程式保存的資訊，或應用程式需要執行一項特定工作時，工具就很有用。如果答案已經在對話中，通常不需要工具。工具也無法自動更新過時的資料，或保證模型選對工作。應用程式會決定提供哪些工作，以及每項工作實際能做什麼。

下圖呈現一次來回：模型請應用程式查詢職缺期限，應用程式找到資料後把日期交回模型，最後模型再回答。

```mermaid
sequenceDiagram
    %% visual-id: tool-use-conversation
    accTitle: 模型如何請應用程式查詢收藏職缺
    accDescr: 使用者詢問 Northstar Books 的 Customer Support Associate 職缺何時截止。應用程式將問題和可用工作的說明交給模型。模型請求查詢這個職缺的申請期限。應用程式找到自己的期限查詢工作、讀取收藏資料、將日期交回模型，最後顯示答案給使用者。
    actor Person as 使用者
    participant App as 應用程式
    participant Model as 模型
    participant Jobs as 收藏職缺清單
    Person->>App: 詢問 Northstar Books 職缺何時截止
    App->>Model: 問題與可用工作的說明
    Model-->>App: 請求查詢 Customer Support Associate 的期限
    App->>App: 依請求找到可用工作
    App->>Jobs: 查詢收藏職缺的申請期限
    Jobs-->>App: 2027-12-15
    App->>Model: 傳回查詢結果
    Model-->>App: 回覆申請期限
    App-->>Person: 顯示答案
```

<!-- lesson-layer: advanced -->

## 一次增加一項工作

第 6 章已經示範模型如何請應用程式搜尋收藏職缺，再取得查詢結果。本章進一步看應用程式如何描述可用工作，並把每個工作名稱接到各自的函式。

第一項工作會搜尋虛構的收藏清單。簡短說明會讓模型知道這項工作能做什麼；Python 函式則負責在本機執行搜尋：

```python
--8<-- "agent-notes/07-tool-use/example/tool_use.py:first-tool"
```

接著新增一項不同的工作，用來查詢職缺期限。因為它做的是另一件事，所以會有另一個名稱：

```python
--8<-- "agent-notes/07-tool-use/example/tool_use.py:second-tool"
```

應用程式需要明確方式，把每個請求名稱交給正確的函式。下方的表格會把兩個名稱分別接到兩個函式。**handler** 是負責執行一項具名工作的函式：

```python
--8<-- "agent-notes/07-tool-use/example/tool_use.py:dispatch"
```

參考章節值得借用的順序是：增加一項具名工作、接上處理函式，再讓原本的 loop 保持不變。它的 Bash 和檔案工具適合 coding agent；這裡則改用搜尋職缺和查詢期限，讓讀者不用懂 shell 或檔案系統也能理解名稱對應表。（[shareAI-lab，`s02_tool_use`](https://github.com/shareAI-lab/learn-claude-code/tree/main/s02_tool_use)，查閱日期：2026-12-01。）

本章由應用程式執行的工具，其工作說明和執行程式碼都由應用程式掌控。有些服務也提供由服務商伺服器執行的 hosted tools。兩種情況下，模型都會收到工作說明並可能提出請求；請求和結果的表示方式則依服務而異。本機範例只用一種簡單、非特定供應商的 Python 寫法。（[OpenAI Function calling](https://developers.openai.com/api/docs/guides/function-calling)、[Anthropic How tool use works](https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works)，查閱日期：2026-12-01。）

## 完整的小範例

完整程式把兩筆虛構職缺、工作說明、函式和名稱對應表放在一起。預先準備的請求可以讓本機程式執行，不需要連接模型：

```python
--8<-- "agent-notes/07-tool-use/example/tool_use.py:complete-program"
```

執行程式會顯示兩項工作說明，以及兩個函式回傳的結果。這些請求是測試資料，不是模型回覆。範例可以證明應用程式會依名稱分派工作並查詢本機資料，但不能證明模型會選對工作或寫出正確答案。範例需要 Python 3.10 以上版本，只使用標準函式庫；不需要帳號、金鑰、網路或真實求職服務。執行指令、預期結果和測試方式請看[範例說明](example/README.md)。

兩項工作都只會讀取虛構資料。助理不會送出求職申請或聯絡雇主。第 8 章會說明權限和防護機制；第 17 章會說明如何連接外部能力。

可以帶走的重點很簡單：**模型提出有名稱的工作請求；應用程式把名稱接到自己負責的工作，再回報結果。**

## 參考資料

- Anthropic，[How tool use works](https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works)，查閱日期：2026-12-01。
- OpenAI，[Function calling](https://developers.openai.com/api/docs/guides/function-calling)，查閱日期：2026-12-01。
- shareAI-lab，[`s02_tool_use/README.zh.md`](https://github.com/shareAI-lab/learn-claude-code/blob/main/s02_tool_use/README.zh.md)，查閱日期：2026-12-01。
