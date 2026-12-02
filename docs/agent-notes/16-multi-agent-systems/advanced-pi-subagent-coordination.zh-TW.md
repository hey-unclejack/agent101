# 16.（選讀）Pi 如何協調 Subagent 任務

*Uncle Jack 的 Agent 筆記 · Pi `v1.7.0` · 原始碼查閱日期：2026-12-02 · 約 8 分鐘*

Pi 的 Subagent 範例，能讓我們看出協調者如何把不同類型的工作串起來。關鍵差別很簡單：有些工作可以分開開始；有些則必須等前一項工作交出結果。這個擴充程式能處理兩種模式，但不會把它們變成同一種工作。

<!-- lesson-layer: plain -->

## 兩個 scout，還是先 scout 再 planner？

Pi 官方範例描述了一種做法：同時請兩個 `scout` Agent 搜尋程式碼庫的不同部分，一個找 models，另一個找 providers。範例也描述了一個串接流程：先由 `scout` 找出 read tool，再由 `planner` 根據這項發現提出改善建議。這些是 Pi README 中記載的範例；我沒有宣稱自己實際執行過這些流程。([Pi `v1.7.0` Subagent 範例 README](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/README.md#usage)。)

第一種做法是分開交辦，兩個 scout 開始工作前不需要先讀對方的筆記。串接流程則有相依關係：planner 的任務會帶入 scout 的發現。如果把兩項工作當成互不相干的平行任務，planner 就沒有可用的起點。

這兩種情況中間都有一位協調者。Parent Agent 會要求 `subagent` 擴充程式執行工作，再接收結果。第 14 章追蹤的是一項工作如何交給單一 child，再收回結果。這篇要往下一層看：擴充程式如何追蹤多項工作，並整理出有用的執行結果。這個範例屬於擴充程式，不是 Pi core 內建功能。([Pi `v1.7.0` 範例 README](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/README.md#features)。)

通用的重點不是「永遠平行執行 Agent」，也不是「永遠串接」。先看一項工作是否真的需要另一項工作的結果。不同方向的調查可以平行進行；後續步驟依賴前面發現時，就適合串接。不管使用哪種方式，協調者仍要收集結果，並決定怎麼處理。

<!-- lesson-layer: advanced -->

## 擴充程式有三種任務模式

README 描述了 `subagent` 呼叫的三種形式：單一任務、多項平行任務，以及串接任務。下表整理它們的差異。([Pi `v1.7.0` 工具模式](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/README.md#tool-modes)。)

<!-- visual-id: pi-subagent-coordination-modes -->
| 模式 | 任務之間的關係 | Parent 會收到什麼？ |
| --- | --- | --- |
| Single | 一個 Agent 接到一項任務 | 一份結果或錯誤 |
| Parallel | 多項獨立任務可以同時執行 | 每項任務的狀態和結果摘要；有些任務可能成功，有些可能失敗 |
| Chain | 各步驟依序執行；後一步可以接收前一步的輸出 | 成功時，最後的回覆包含最後一步的輸出；失敗時，回報失敗步驟並停止 |

這張表描述的是 Pi `v1.7.0` 的擴充程式，不是所有 Agent 系統的通用分類。共享工作區或 peer-to-peer 設計也可能用不同方式協調工作。

在 chain 模式中，擴充程式會把下一項任務中的 `{previous}` 替換成前一個 Agent 的最後一段文字，再開始下一步。如果某一步失敗，擴充程式會回報失敗步驟的資訊並停止，不會讓後續步驟在缺少輸入的情況下繼續。成功時，送給 parent model 的工具回覆包含最後一步的輸出；結構化的 details 則保留所有步驟的紀錄。([Pi `v1.7.0` chain 執行方式](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/index.ts#L707-L765)。)

平行模式還有另一項工作：在任務進行期間，維持每項工作的身分和狀態。擴充程式會先替每項任務建立 `pending` 結果，收到進度時更新紀錄，完成時再更新狀態。這個版本最多接受 8 項任務，同時最多執行 4 項。工作者池會依照任務原本的位置存放結果，因此即使任務完成的時間不同，最後的摘要仍會按照提交順序排列。([Pi `v1.7.0` 限制](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/index.ts#L38-L42)；[平行任務狀態與結果處理](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/index.ts#L768-L854)；[限制並行數量的工作者池](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/index.ts#L262-L280)。)

平行任務的摘要可以同時回報已完成和失敗的工作。它不要求所有 child 都成功，才回傳其他任務的結果。這時 Parent 就需要判斷：成功的部分是否足以繼續？失敗的任務要不要重試？還是整體結果仍不完整？擴充程式負責回報執行結果，但不負責判斷整個任務是否已解決。([Pi `v1.7.0` 平行結果組裝](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/index.ts#L814-L853)；[README 的錯誤處理說明](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/README.md#error-handling)。)

## 協調者也要控制回傳內容

Pi 會將每項平行任務的摘要限制在 50 KB。README 說，更完整的結果仍保存在 tool details；8 項任務合計最多可能有約 400 KB 的個別輸出。這是這個版本的限制，不是每個系統都適合採用的預設值。縮短摘要可以避免 parent 的上下文塞入太多內容，但 parent 必須知道目前看到的可能是摘要，而非完整紀錄。([Pi `v1.7.0` 輸出顯示和限制](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/README.md#output-display)；[輸出截斷與結果組裝](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/index.ts#L223-L231)。)

另外還有一項用量統計細節：README 說 child 的用量會顯示在任務 details 中，但不會加進呼叫端 session 的統計總數。如果只看 parent 的總計，數字可能沒有包含擴充程式啟動的所有工作。這個範例會顯示個別 child 的用量，但分開顯示不等於完整的系統成本報表。([Pi `v1.7.0` 限制](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/README.md#limitations)。)

我把這個設計理解成由協調者統籌的系統：Parent 選擇任務，擴充程式追蹤任務狀態、限制輸出，再把結果交回來檢查。這個擴充程式沒有展示 Agent 彼此在共享工作區中協商。它的平行任務是各自執行；chain 則依照指定的順序傳遞輸出。因此 Pi 是「如何協調工作」的一種實作案例，不能據此認定所有多 Agent 系統都應該由中央協調者管理。

值得保留的是責任分工：擴充程式負責安排任務執行，Parent 仍要整合各項發現，整理出最後的答覆。任務狀態全部顯示成功，不代表內容正確；收到摘要，也不等於已核對最終結果。

## 參考資料

- Pi，[`v1.7.0` Subagent 範例 README](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/README.md)，查閱日期：2026-12-02。
- Pi，[`v1.7.0` Subagent 擴充程式原始碼](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/subagent/index.ts)，查閱日期：2026-12-02。
