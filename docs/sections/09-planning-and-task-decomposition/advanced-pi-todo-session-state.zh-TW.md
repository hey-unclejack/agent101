# 09.（選讀）Pi 如何把待辦清單保存在 Session History

*Uncle Jack 的 Agent 筆記 · 原始碼檢查日期：2026-12-01 · 約 6 分鐘*

我以前以為 Agent 的待辦清單就像一塊固定的白板，對話往前走，清單也一路跟著走。只要使用者回到較早的對話位置、改走另一條路，這個想法就不成立了。Pi 的 todo extension 提供了一種做法：把待辦清單的快照記在對話歷史中，再依目前開啟的路徑重建清單。

這篇拆解的是 Pi `v1.7.0` 的原始碼，不代表所有 Agent，也不是 Pi 內建的待辦功能。專案將它列為 extension 範例。[固定版本的原始碼](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/todo.ts#L1-L9)和[extension 指南](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/extensions.md#L1-L15)都清楚標出這個界線。

<!-- lesson-layer: plain -->

## 計畫可能走上不同路徑

繼續用 Northstar Books 的求職助理當例子。我請它比較一個收藏的客服職缺和我的偏好，並寫一份不寄出的應徵說明。助理先列出幾個步驟：閱讀職缺、比較條件、草擬說明、檢查內容是否有根據。

假設我回到對話較早的位置，改問另一個職缺。新路徑可能有不同的資訊，也可能完成了不同步驟。如果助理仍顯示第一條路徑的清單，就可能把上一個版本做完的事，錯標成這個版本也做完了。分岔前記下的內容是兩條路徑共用的；分岔之後，各自可能記下不同步驟，所以第二條路徑不該默默沿用第一條路徑後來的更新。

這有點像一本可以分岔的筆記本。每條路徑都記下自己走過的更新；打開其中一條時，清單應該符合一路走到這裡的紀錄。清單仍然不會替助理查資料，也不能證明某項工作真的完成；它記錄的是系統回報的進度。

Pi 的範例示範了一種做法。它的待辦清單由選用的擴充功能（extension）提供。清單改變時，extension 會把一份副本跟工具結果一起記錄下來。Session 開啟或切換分支時，它再依照那條路徑上的更新重建清單。分岔前的共同紀錄會保留下來；只有分岔之後的更新可能不同。若產品允許使用者嘗試不同方向，這種做法就有幫助；如果對話從不分岔，額外的紀錄可能沒有太大價值。

可以帶走的想法很簡單：**如果任務狀態需要跟著對話分支，就在該分支上留下可還原的狀態紀錄。**待辦清單依舊只是紀錄，不能證明背後的工作已經完成。

<!-- lesson-layer: advanced -->

## Extension 同時保留工作副本和歷史快照

Pi 範例會在執行期間，把 `todos` 和 `nextId` 放在記憶體裡。`todo` 工具回傳時，結果有兩個部分：工具互動中可讀的文字，以及一個 `details` 物件，裡面包含操作類型、待辦項目的副本和下一個 ID。這份副本就是 extension 之後重建狀態時會用到的快照。[固定版本的狀態欄位](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/todo.ts#L16-L32)和[工具實作](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/todo.ts#L125-L204)都可以在原始碼中查看。

記憶體中的陣列方便下一次工具呼叫使用。Session History 裡的快照，則提供一份可在工作副本消失、或使用者選擇另一條路徑後讀取的紀錄。原始碼註解說，extension 把狀態存在工具結果的 `details`，而不是另外寫入檔案。[Pi 的 Session 格式會把歷史項目組成一棵連結的樹](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/session-format.md#L1-L4)。

Extension 每次執行操作，都會附上操作後的完整清單，而不只記一條「新增這個項目」的指令。重建時就能直接取用該路徑上最新的快照，不必重新執行前面每次新增或切換狀態的操作。這樣比較直接，但也會在歷史中重複保存目前清單。這是這份實作的取捨，不是所有待辦系統都必須照做。

## 從目前開啟的分支重建

`reconstructState` 函式會先清空 `todos`，並將 `nextId` 重設。接著，它逐筆讀取目前 Session Branch 的紀錄；不是訊息的項目會略過，不是 `todo` 工具結果的訊息也會略過。遇到有 `details` 的工具結果時，就用那份快照取代目前工作副本。由於它依序讀取這條分支，最後一份 todo 快照就會成為目前狀態。[重建函式在這裡](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/todo.ts#L97-L120)。

Session 開啟，以及 Session Tree 改變時，extension 都會重新執行這項重建。第二個事件很重要：切換到另一條分支後，屬於目前清單的更新也可能改變。Pi 範例會重新讀取新分支上的紀錄，而不是把剛才那條路徑的記憶體清單直接帶過來或與新清單合併。[事件註冊在這裡](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/todo.ts#L121-L123)。

Extension 還註冊了 `/todos`，讓使用者查看目前清單。這個畫面讀取同一份工作副本；它不會判斷待辦事項是否真的完成。[指令註冊在這裡](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/todo.ts#L269-L282)。

## 這個設計能做到什麼，不能證明什麼

這種設計把待辦清單連到產生它的歷史路徑。其他實作可以使用檔案、資料庫或另一種事件紀錄；Pi 的範例選擇把快照附在工具結果上，再依目前分支重建記憶體中的清單。這是其中一種設計，不是通用規定。

清單仍然依賴工具更新。如果某一步從未被記錄，extension 就無法從待辦歷史還原它。而且，`done` 只表示 extension 記錄的狀態；它不能檢查助理是否真的讀過職缺，也不能判斷應徵說明是否正確。第 9 章提到的證據檢查仍然重要。

前一篇[TodoWrite 實作選讀](advanced-todowrite-implementation.md)拆解的是另一種做法：管理器把任務狀態放在執行中的程式記憶體裡，並定期提醒模型更新。Pi 範例則多說明了狀態如何跟著使用者選擇的對話分支還原。兩種設計都不能證明模型拆解得好，或正確完成了工作。第 10 章會再談如何管理 Session Context 與較長時間內需要保留的資訊。

## 參考資料

- Pi，[`v1.7.0` 的 `todo.ts` extension 範例](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/todo.ts)，檢查日期：2026-12-01。
- Pi，[`v1.7.0` 的 `session-format.md`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/session-format.md)，檢查日期：2026-12-01。
- Pi，[`v1.7.0` 的 Extensions 指南](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/extensions.md)，檢查日期：2026-12-01。
