# 進階：Pi 的 Subagent 擴充如何委派工作（選讀）

*Uncle Jack 的 Agent 筆記 · Pi `v1.7.0` · 原始碼查閱日期：2026-12-02 · 約 8 分鐘*

Pi 的程式庫包含一個 Subagent 範例，但它是 **extension**（擴充程式），也就是
可以改變 Pi 行為的附加元件，不是 Pi core 內建功能。它會註冊一個 `subagent`
工具，啟動另一個 Pi 程序執行任務，再把 child 的輸出交回 parent。這是實作
[Subagents](index.md) 中 parent/child 概念的一種方式，不是所有 Subagent 都必須
採用的架構。([Pi 固定版本的範例說明](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/README.md)；
[擴充程式原始碼](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/index.ts)。)

<!-- lesson-layer: plain -->

## 一項交辦，一個獨立程序

假設 Northstar 請名為 `scout` 的專家，只列出某份已儲存職缺說明中明確寫出的
要求。任務會告訴 child 要檢查哪一份職缺；擴充程式不會自動把 parent 的對話
複製到 child 的上下文。Child 必須在任務中收到職缺內容，或有工具可以讀取它。
擴充程式會找到所選 Agent 的設定，再啟動另一個 Pi 程序執行工作。這個 Agent 是
由 parent 委派工作的 Subagent（子 Agent）。Child 有自己的
上下文視窗，工作時會傳回訊息；最後，擴充程式將結果交還 parent。

Profile 也是交辦內容的一部分。它可以提供某個角色專用的指示，也可以選擇設定
model 或工具清單。擴充程式會依名稱選擇 profile，再把它和 parent 提供的任務組合
起來。因此 parent 的呼叫不只是「再啟動一個和自己一樣的 Agent」；Child 可以被
設定成更專注的角色。原始碼不表示 child 會收到 parent 對話中的所有內容。

範例 README 說明 child process 有獨立的上下文視窗；原始碼也顯示每次呼叫
Subagent 都會啟動另一個程序。這表示 child 有獨立的對話上下文，**不**表示它
和電腦隔離，也不表示它受到安全沙箱保護。它能使用哪些作業系統權限，仍取決於
Pi 和擴充程式的執行方式。([Pi `v1.7.0` README](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/README.md)；
[Pi 安全指引](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/security.md)。)

這個範例讓結果回傳的路徑變得清楚：parent 呼叫工具、child 執行工作、訊息回傳，
接著 parent 收到工具結果。以下會追蹤這個單一流程。擴充程式也支援批次和串接
模式，但理解一次委派不需要先學那些內容。

<!-- lesson-layer: advanced -->

## 追蹤任務如何送進 child

程序啟動前，擴充程式要做兩件事。先解析指定的 Agent profile。Pi 範例的 profile
是 Markdown 檔案，包含名稱、說明、選擇性的 model 或工具設定，以及指示。然後，
擴充程式會組出 child 的命令列參數。如果 profile 有指示，它會先把指示寫入暫存
檔，再把檔案路徑交給 child；接著把委派的任務附加為 child 的輸入。([`resolveAgent`
與 `agents.ts` 中的 Agent 探索邏輯](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/agents.ts#L108-L147)；
[`index.ts` 的 `runSingleAgent`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/index.ts#L340-L408)。)

Child 以 JSON 模式啟動，並停用 session 儲存。白話來說，擴充程式要求 child
輸出結構化事件，並且不重用 parent 的對話 session。這些參數和獨立程序都是
Pi 的設計選擇；其他 framework 也可能在同一個程序裡執行 child、共享部分狀態，
或用其他方式轉移控制權。([Pi `runSingleAgent`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/index.ts#L365-L372)。)

```mermaid
sequenceDiagram
    %% visual-id: pi-subagent-process-roundtrip
    accTitle: Pi 的 Subagent 擴充如何將工作交給 child process 並取回結果
    accDescr: Parent Agent 呼叫 subagent 工具。擴充程式解析 profile，並帶著任務啟動獨立 Pi 程序。Child 將 JSON 事件寫到標準輸出。擴充程式讀取已完成訊息並向 parent 發送進度。Child 程序結束後，擴充程式回傳工具結果；parent 會先檢查狀態和內容，再決定是否使用。
    participant Parent as Parent
    participant Extension as 擴充程式
    participant Child as Child Pi
    Parent->>Extension: 呼叫 subagent
    Extension->>Extension: 解析 profile
    Extension->>Child: 啟動 Pi（JSON）
    Child-->>Extension: JSON 訊息
    Extension-->>Parent: 進度
    Child-->>Extension: 程序結束
    Extension-->>Parent: 工具結果
    Parent->>Parent: 檢查狀態和內容
```

按圖由上往下看：parent 呼叫擴充程式，child 在獨立程序中執行；訊息先作為進度
回傳，最後再回傳工具結果。Parent 會先檢查結果才使用。Child 會把 JSON 事件逐行
寫到標準輸出。擴充程式解析完整的事件列，並保留
部分已完成訊息，包括 user、assistant 和 tool-result 訊息。新訊息抵達時，
擴充程式可以透過 Pi 的 extension API 發送部分更新。這種進度更新和最終工具
結果不同：更新只表示擴充程式目前收到哪些內容；要等 child 執行完畢，最終結果
才會回傳。([JSON 事件處理與標準輸出監聽](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/index.ts#L417-L449)；
[程序事件監聽](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/index.ts#L481-L505)。)

擴充程式會把這項能力註冊成工具，因此 parent 會透過自己 Agent 執行中的一般
工具結果路徑，收到 child 的回答。在這個例子中，child 不會接手直接回覆使用者。
Parent 可以先把回傳清單和整個任務比對，再決定要告訴使用者什麼。([工具註冊與
`execute`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/index.ts#L572-L590)；
[單一任務結果](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/index.ts#L802-L834)。)

## 回傳結果，也要回報失敗

Child 結束後，擴充程式會記錄它的結束代碼或終止訊號，並將狀態分類為完成、
失敗或取消，再把收到的輸出包成工具結果。如此一來，如果 child 沒有成功完成，
parent 會收到失敗狀態，而不是一份看起來正常的答案。([結果分類](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/index.ts#L507-L528)；
[工具結果的組裝](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/index.ts#L802-L834)。)

如果執行中的 subagent 呼叫被取消，擴充程式會向 child 傳送終止訊號；如果程序在 5 秒內仍未停止，
就會再送出更強的強制終止訊號。清理程序時，它也會刪除暫存的指示檔。這些是此
範例的程序管理細節，不是每種 Subagent 系統都必須採用的行為。([取消處理](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/index.ts#L450-L466)；
[暫存檔清理](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/index.ts#L529-L541)。)

這也是為什麼呼叫端要同時查看狀態和文字。擴充程式的結果會包含收到的訊息，以及
`completed`、`failed` 或 `aborted` 等狀態。程序出錯前收到一些回答，不代表任務已
完整完成。Pi 的範例會把這個差別交給 parent 判斷；Parent 仍要決定部分結果是否可用，
或應該丟棄。

完整擴充程式超過 1,000 行，因為它還實作了 Agent 探索、平行和串接模式、並行數
限制、進度顯示與結果格式化。我把這些細節留在範圍外，讓委派流程保持清楚。這份
原始碼分析不表示我曾在此執行過擴充程式、不表示 child 的結果正確，也不表示獨立
程序就是安全邊界。

主文的通用概念比 Pi 的實作簡單：把明確範圍的任務交給 child、接收成果，再由
parent 檢查如何使用。Pi `v1.7.0` 展示其中一種實作。([Pi 範例 README，版本
`v1.7.0`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/README.md)。)

## 參考資料

- Pi，[`v1.7.0` Subagent 範例 README](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/README.md)，查閱日期：2026-12-02。
- Pi，[`v1.7.0` Subagent 擴充程式原始碼](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/index.ts)，查閱日期：2026-12-02。
- Pi，[`v1.7.0` Agent profile 探索原始碼](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/agents.ts)，查閱日期：2026-12-02。
- Pi，[Run Pi safely](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/security.md)，查閱日期：2026-12-02。
