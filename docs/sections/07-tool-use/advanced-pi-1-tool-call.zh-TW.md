# 07.（選讀）跟著 Pi 的一次工具呼叫

*Uncle Jack 的 Agent 筆記 · 更新日期：2026-12-01 · 約 7 分鐘*

在工具使用章裡，模型會提出一個有名稱的任務，應用程式
再把這個名稱接到自己能執行的工作。我想看看，從提出要求到真正執行
之間，程式還做了什麼。Pi 的 agent 套件把這些步驟清楚地放在原始碼中，
適合拿來觀察。

這是一篇從 Pi `v1.7.0` 原始碼出發的選讀文章，原始碼核對日期為
2026-12-01。當天 Pi 的發布頁將此版本列為最新版本；不過，以下仍是
特定版本的程式碼，不代表所有 agent 都必須採用相同設計。
（[Pi 發布版本](https://github.com/earendil-works/pi/releases)）

<!-- lesson-layer: plain -->

## 提出要求只是開始

想像工具使用章的 Northstar Books 助理收到這個問題：「Customer Support
Associate 這個職缺何時截止？」模型可能會提出呼叫 `get_application_deadline`
工具，並附上職稱。這是本課程用來說明概念的情境；Pi 本身並沒有這個
求職工具。

即使模型說出了工具名稱，應用程式仍有事情要做。它要找到名稱相符的
工具、檢查模型提供的資料、執行對應操作，再回報發生了什麼。如果名稱
不存在，或提供的資料不符合預期，程式不應該照樣執行。

在 Pi 中，每個工具都有一份定義和一個 `execute` 函式。定義會告訴
agent 這項能力的名稱，以及輸入資料的格式；`execute` 函式才是真正
執行工作的地方。Pi 在要求和這個函式之間安排了準備與檢查步驟。有些
設定也會在執行前呼叫一個 hook，讓它有機會阻止這次呼叫。Hook 是由
周邊應用程式提供的可選檢查點。

例如，成功的路徑會找到相符工具、確認職稱符合格式、執行查詢，再回傳
截止日期。如果工具名稱拼錯，應用程式可以在查詢任何資料前就回傳錯誤。
把這兩種路徑放在一起看，就能分辨模型提出的要求和程式實際做的工作。

重點可以簡單地說：**模型提出工具呼叫，表示它建議執行一項工作；程式
仍要確認這項要求是否對應到可執行的工具，再回報結果。**提出要求不
等於工作已經完成。

這個角度適合用來追查結果錯誤，或思考應用程式應該在哪裡檢查工具
要求。但它也有界線。Pi 的檢查步驟只描述這個版本如何執行工具；光靠
這些步驟，無法判斷操作是否恰當、使用者是否授權，或資料是否可靠。這些
是另外的設計問題。

<!-- lesson-layer: advanced -->

## 從提出要求到回傳結果

Pi 的 `agent-loop.ts` 提供了一條清楚的路徑來觀察一次工具呼叫。Agent
loop 會透過幾個輔助函式準備、執行並完成呼叫。匯出的
[`runToolCall`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/agent/src/agent-loop.ts#L814-L822)
會用相同階段直接處理單次呼叫；它本身不會發出 loop 事件，也不會新增
結果訊息。在一般 agent loop 中，循序與平行的批次處理函式會呼叫準備和
執行函式，再建立工具結果訊息。以下只追蹤一次呼叫共用的生命週期，暫不
討論批次處理方式。

| 階段 | Pi 做什麼 | 工具執行前可能發生什麼 |
| --- | --- | --- |
| 尋找 | [`prepareToolCall`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/agent/src/agent-loop.ts#L708-L779) 會在可用工具中尋找名稱相符的項目。 | 找不到時，Pi 會建立錯誤結果。 |
| 準備與檢查 | [`prepareToolCallArguments`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/agent/src/agent-loop.ts#L694-L706) 可以調整輸入；接著 Pi 會依工具的 schema 驗證輸入。 | 準備或驗證失敗時，Pi 會回傳錯誤結果，不呼叫 `execute`。 |
| 可選檢查點 | 若有設定，`beforeToolCall` 會收到這次要求、檢查過的輸入和目前情境。 | Hook 可以阻擋呼叫；此時 Pi 會產生錯誤結果並略過執行。 |
| 執行 | [`executePreparedToolCall`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/agent/src/agent-loop.ts#L824-L860) 會呼叫匹配工具的 `execute` 函式，並傳入呼叫 ID 和檢查過的輸入。 | 如果執行時丟出錯誤，Pi 會接住錯誤並轉成錯誤結果。 |
| 完成 | [`finalizeExecutedToolCall`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/agent/src/agent-loop.ts#L862-L913) 可以呼叫可選的 `afterToolCall` hook，並回傳最終結果。接著 loop 會建立 [`toolResult` 訊息](https://github.com/earendil-works/pi/blob/v1.7.0/packages/agent/src/agent-loop.ts#L933-L947)。 | 操作或 hook 失敗時，回傳結果會帶有錯誤標記。 |

這張表顯示了一個重要界線：**驗證是在檢查提供的輸入是否符合工具宣告
的格式，並不會判斷要求的操作是否應該被允許。**Pi 提供 hook 讓周邊
程式介入，但 hook 只是其中一種機制。後續的權限與防護措施章會討論
這些政策。

錯誤路徑不是事後才補上的。Pi 原始碼指出，找不到工具、輸入驗證失敗、
呼叫被阻擋、操作中止或執行時丟出錯誤，都會成為帶有 `isError: true`
的結果。即使工具函式從未執行，周邊 loop 仍能記錄這次呼叫的結果。成功
與錯誤結果都是系統後續可能需要的資訊，不應混為一談。

還有另一個界線要記得：在主要 loop 中，模型的一次回覆可能包含多個
工具呼叫。Pi 有額外邏輯來循序或平行處理這些呼叫。本篇刻意停在單次
呼叫，因此不討論批次規則，也不細講周邊發出的事件。那是不同於單次
呼叫內部流程的問題。

這篇的重點不是每個 agent 都該照搬 Pi 的函式名稱或 hook 設計，而是工具
執行包含幾個不同階段。檢視一個 agent 時，可以依序問：在哪裡找到要求
的工具名稱？在哪裡檢查輸入？實際操作在哪裡執行？成功或失敗又如何
回到 loop？

## 參考資料

- Pi，[`v1.7.0` 的 `agent-loop.ts`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/agent/src/agent-loop.ts)，核對日期：2026-12-01。
- Pi，[`v1.7.0` 的 `types.ts`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/agent/src/types.ts)，核對日期：2026-12-01。
- Pi，[發布版本](https://github.com/earendil-works/pi/releases)，核對日期：2026-12-01。
