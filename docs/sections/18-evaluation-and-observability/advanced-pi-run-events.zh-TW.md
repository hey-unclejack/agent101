# 18.（選讀）Pi 如何讓 Agent 執行過程可供檢視

*Uncle Jack 的 Agent 筆記 · Pi 原始碼 commit `8a2fe6a6d6a86f1524079755e3698d012176e841` · 查閱日期：2026-12-02 · 約 6 分鐘*

**Pi 可以顯示一次執行中的步驟，但這些步驟不能告訴我任務做得好不好。** 這正是這個案例值得看的地方：Pi 的事件串流能幫我檢視某一次執行；要評估它，仍然需要主文提到的成功標準。

<!-- lesson-layer: plain -->

## 最後的答案看不到過程

想像 Northstar Books 請求職 Agent 找出台北的日間兼職設計工作。Agent 搜尋職缺、讀取結果，再整理成摘要。如果摘要漏掉重要條件，光看答案可能無法看出問題從哪裡開始。

Pi 的 Agent Core 會在執行過程中提供事件。簡單來說，一次 **run（執行）** 是處理一項請求的完整嘗試；一次 run 可以包含不只一個 **turn（回合）**：Agent 詢問模型、處理模型要求的工具工作，之後可能再問一次模型。工具交接不一定代表整次 run 結束。

可以把它想成同時觀察一趟完整的求職搜尋，以及其中一個個步驟。Run 是整趟嘗試；turn 是一段模型工作，以及它可能帶來的工具執行。觀察者可以透過 Pi 的事件追蹤這些邊界，並看出工具何時開始、何時回傳。

假設 Agent 搜尋職缺、收到結果，接著再請模型整理。我會預期看到 run 開始、一個 turn 開始、工具活動、該回合結束、另一個 turn 開始，最後整次 run 結束。這個順序表示 Agent 不只是直接產生一個答案，也讓我知道摘要看起來忽略搜尋結果時，該從哪些地方檢查。

這有助於回答「這次執行發生了什麼事？」但它不能回答「Agent 是否符合請求？」要判斷這件事，我仍需要明確標準，例如「除非職缺有寫明，否則不要把工作時段說成日間」。Pi 的事件可以協助調查結果，不能取代主文所說的評估。

<!-- lesson-layer: advanced -->

## Pi 會分層顯示一次執行

我在 2026-12-02 查閱了 Pi 官方 `@earendil-works/pi-agent-core` 文件，版本固定在 commit [`8a2fe6a`](https://github.com/earendil-works/pi/commit/8a2fe6a6d6a86f1524079755e3698d012176e841)。它的 `Agent` API 讓應用程式訂閱事件。README 分別說明了單純提示和觸發工具呼叫時的事件順序。第二種順序顯示，一項請求可能跨越多個 turn。這些事件名稱和細節描述的是此版本的 Pi，不是所有 Agent 共用的標準。([Pi Agent Core README，〈Event Flow〉](https://github.com/earendil-works/pi/blob/8a2fe6a6d6a86f1524079755e3698d012176e841/packages/agent/README.md#event-flow)。)

為了方便說明，我把 Pi 的事件分成執行過程中的四個部分：

- **整次執行：** `agent_start` 和 `agent_end` 標示一次請求從開始到結束。
- **回合：** `turn_start` 和 `turn_end` 夾住每一個模型與工具回合。
- **訊息：** `message_start` 和 `message_end` 適用於使用者、assistant 和工具結果訊息。`message_update` 則呈現串流中的 assistant 訊息。
- **工具執行：** `tool_execution_start`、`tool_execution_update` 和 `tool_execution_end` 顯示工具何時啟動、回報進度及完成。

下圖整理了 Pi 文件記載的工具呼叫順序。這是根據原始文件重建的圖，不是實際擷取的 Northstar 執行紀錄。模型回應要求使用工具後，Pi 會在執行時送出工具生命週期事件、把工具結果加入對話，並在這個文件範例中開始下一個 turn。事件訂閱者會在 run 進行時收到這些通知。訊息事件能看出訊息何時開始、串流更新與結束；工具事件則呈現工具實際執行的區間。([Pi Agent Core README，〈With Tool Calls〉與〈Event Types〉](https://github.com/earendil-works/pi/blob/8a2fe6a6d6a86f1524079755e3698d012176e841/packages/agent/README.md#with-tool-calls)。)

下圖追蹤文件記載的一次工具往返，以及接續的模型回應。它只列出 Pi 發出的事件，沒有試圖畫出模型或工具的所有內部互動。圖中包含使用者訊息的開始與結束事件；重複出現的串流更新則合併為同一類事件。

```mermaid
sequenceDiagram
    %% visual-id: pi-run-event-sequence
    accTitle: Pi 為一次工具往返發出 run 和 turn 事件
    accDescr: 使用者提交提示後，Pi 會送出 agent_start 和 turn_start，再送出使用者訊息的 message_start 和 message_end。assistant 回應要求使用工具時，Pi 會送出 assistant 訊息事件、tool_execution_start 和 tool_execution_end，以及工具結果訊息的開始與結束事件。Pi 送出 turn_end，接著為模型的後續回應開始第二個 turn，並送出 assistant 訊息事件和 turn_end，最後以 agent_end 結束這次 run。Message start 和 end 之間可能有串流更新事件。
    actor User as 使用者
    participant Pi as Pi Agent
    participant Observer as 事件訂閱者
    User->>Pi: 提交一項請求
    Pi-->>Observer: agent_start
    Pi-->>Observer: turn_start
    Pi-->>Observer: message_start / message_end（使用者）
    Pi-->>Observer: message_start / update* / end（assistant 工具呼叫）
    Pi-->>Observer: tool_execution_start / update* / end
    Pi-->>Observer: message_start / message_end（工具結果）
    Pi-->>Observer: turn_end
    Pi-->>Observer: turn_start
    Pi-->>Observer: message_start / update* / end（assistant 回覆）
    Pi-->>Observer: turn_end
    Pi-->>Observer: agent_end
```

事件串流和完整評估之間，還有一個重要的缺口：事件告訴我 run 中有哪些部分實際發生，卻沒有包含「工作時段必須來自職缺內容」這項求職規則，也不會判斷答案是否符合規則。這個判斷需要評估案例和相應標準。

Pi 文件描述的事件串流也沒有保證外部觀察者已把資料保存成持久化的 trace。應用程式可以訂閱並檢查事件；資料保存、遮蔽敏感資訊、存取權限與保留期限則需要另外設計。文件也指出，低階 `agentLoop()` API 會依順序保留事件，但不會等待非同步觀察者完成工作才繼續產生事件。若應用程式需要更明確的回呼等待界線，應依 Pi 文件區分這個 API 和 `Agent` class 的行為。([Pi Agent Core README，〈Low-Level API〉](https://github.com/earendil-works/pi/blob/8a2fe6a6d6a86f1524079755e3698d012176e841/packages/agent/README.md#low-level-api)。)

從 Pi 可以帶走的結論很實際，也不必說得太多：Run 和 turn 事件讓一次執行的路徑比較容易檢查。它們是某次嘗試留下的證據，不是成功判定，也不是完整的正式環境可觀測性系統。因此第 18 章會把評估與可觀測性分開說明；第 19 章再處理長期營運系統需要的工作。

## 參考資料

- Pi，[`@earendil-works/pi-agent-core` README：Event Flow、Event Types 與 Low-Level API](https://github.com/earendil-works/pi/blob/8a2fe6a6d6a86f1524079755e3698d012176e841/packages/agent/README.md)，固定在 commit `8a2fe6a6d6a86f1524079755e3698d012176e841`，查閱日期：2026-12-02。
- Pi，[`agent-loop.ts`](https://github.com/earendil-works/pi/blob/8a2fe6a6d6a86f1524079755e3698d012176e841/packages/agent/src/agent-loop.ts)，固定在同一 commit；用來核對 turn 與 run 事件如何伴隨續跑和工具結果送出。
- 主文：[Evaluation and Observability](index.md)。
