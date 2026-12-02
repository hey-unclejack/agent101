# 09.（選讀）Pi 如何把待辦清單保存在 Session History

*Uncle Jack 的 Agent 筆記 · 原始碼檢查日期：2026-12-02 · 約 6 分鐘*

我以前以為 Agent 的待辦清單就像一塊固定的白板，對話往前走，清單也一路跟著走。只要使用者回到較早的對話位置、改走另一條路，這個想法就不成立了。Pi 的待辦擴充會嘗試從所選路徑上的工具結果重建清單。能還原到什麼狀態，要看這些結果是怎麼保存的。

這篇拆解的是 Pi `v1.7.0` 的原始碼，不代表所有 Agent，也不是 Pi 內建的待辦功能。專案將它列為 extension 範例。[固定版本的原始碼](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/todo.ts#L1-L9)和[extension 指南](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/extensions.md?plain=1#L3283-L3294)都清楚標出這個界線。

<!-- lesson-layer: plain -->

## 計畫可能走上不同路徑

繼續用 Northstar Books 的求職助理當例子。我請它比較一個收藏的客服職缺和我的偏好，並寫一份不寄出的應徵說明。助理先列出幾個步驟：閱讀職缺、比較條件、草擬說明、檢查內容是否有根據。

假設我回到對話較早的位置，改問另一個職缺。新路徑可能有不同的資訊，也可能完成了不同步驟。如果助理仍顯示第一條路徑的清單，就可能把上一個版本做完的事，錯標成這個版本也做完了。分岔前記下的內容是兩條路徑共用的；分岔之後，各自可能記下不同步驟，所以第二條路徑不該默默沿用第一條路徑後來的更新。

這有點像一本可以分岔的筆記本。每條路徑都記下自己走過的更新；打開其中一條時，清單應該符合一路走到這裡的紀錄。清單仍然不會替助理查資料，也不能證明某項工作真的完成；它記錄的是系統回報的進度。

Pi 的範例會把清單附在每次待辦工具的結果上。開啟工作階段或切換分支時，擴充會讀取所選路徑上的紀錄。`v1.7.0` 有個細節：如果我新增「閱讀職缺」、勾選完成，再回到剛新增的位置，執行中的工作階段可能仍顯示已勾選。切換狀態前寫入磁碟的副本則仍記著未勾選。[新增和切換狀態的實作顯示兩份紀錄如何出現差異](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/todo.ts#L164-L195)。

**如果待辦清單需要跟著對話分支走，就要保存後續操作無法改寫的歷史紀錄。**使用者想從共同的對話紀錄嘗試不同路徑時，這些額外紀錄就派得上用場。從不分岔的簡單對話，也許只需要保留目前的清單。

<!-- lesson-layer: advanced -->

## 工具結果附上清單

Pi 範例會在記憶體中保存 `todos` 和 `nextId`。`todo` 工具會回傳可讀文字，以及包含操作類型、清單和下一個 ID 的 `details` 物件。常見的 `[...todos]` 寫法會建立新陣列，但裡面的項目仍是同一批待辦物件。[結果欄位](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/todo.ts#L18-L29) · [執行中的狀態](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/todo.ts#L105-L108) · [工具實作](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/todo.ts#L135-L218)

Pi 會把工具結果存進工作階段歷史，歷史紀錄彼此連成一棵樹。擴充可以直接取用所選路徑上的最後一份清單，省去逐一重做新增或切換狀態的操作。每次都附上整份清單會重複保存資料，但查找過程很直接。[工作階段檔案格式](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/session-format.md?plain=1#L1-L5) · [Pi 如何儲存訊息](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/session-manager.ts#L1220-L1235)

## 從目前開啟的分支重建

`reconstructState` 函式會先清空 `todos`，並重設 `nextId`。它從最早到最新走訪目前的分支，找出 `todo` 工具的結果。遇到附有 `details` 的結果，就把 `details.todos` 與 `details.nextId` 直接設為目前的狀態。最後採用的是這條路徑上最後一筆符合條件的紀錄。[重建函式](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/todo.ts#L110-L129) · [分支走訪順序](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/session-manager.ts#L1487-L1501)

擴充收到 `session_start` 或 `session_tree` 事件時會重建清單，切換到另一個分支就屬於後者。使用者可以用互動模式中的 `/todos` 指令查看重建後的清單。[事件註冊](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/todo.ts#L131-L133) · [指令註冊](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/todo.ts#L290-L304)

## 回到較早的分支，可能還看得到後來打的勾

呼叫 `toggle` 時，擴充會直接修改原有物件上的 `todo.done`。先前的 `add` 結果仍指向同一個物件，所以就算記憶體中的分支只讀到新增結果，也可能顯示 `done: true`。我用測試替身提供工作階段與事件，呼叫原擴充的 `add`、`toggle` 和重建函式。分支只保留最初的新增結果時，`list` 顯示 `[x]`。改從切換狀態前保存的 JSON 載入新增結果，再用同一個函式重建，`list` 顯示 `[ ]`。[新增與切換狀態的實作](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/todo.ts#L164-L195)

若 Pi 將工作階段存到磁碟，工作階段管理器會把新紀錄寫成 JSON Lines，每一行是一個 JSON 物件。之後修改記憶體中的待辦物件，也不會改寫已經附加到檔案的那一行 JSON。因此，對於分支上的同一個位置，磁碟與記憶體中的紀錄可能顯示不同狀態。[工作階段管理器的寫入流程](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/session-manager.ts#L1184-L1209)

清單仍然依賴工具更新。如果某一步從未被記錄，extension 就無法從待辦歷史還原它。而且，`done` 只表示 extension 記錄的狀態；它不能檢查助理是否真的讀過職缺，也不能判斷應徵說明是否正確。第 9 章提到的證據檢查仍然重要。

前一篇[TodoWrite 實作選讀](advanced-todowrite-implementation.zh-TW.md)拆解的是另一種做法：管理器把任務狀態放在執行中的程式記憶體裡，並定期提醒模型更新。Pi 範例則說明還原分支時，歷史紀錄的保存方式為什麼重要。兩種設計都不能證明模型拆解得好，或正確完成了工作。第 10 章會再談如何管理 Session Context 與較長時間內需要保留的資訊。

## 參考資料

- Pi，[`v1.7.0` 的 `todo.ts` extension 範例](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/todo.ts)，檢查日期：2026-12-02。
- Pi，[`v1.7.0` 的 `session-format.md`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/session-format.md)，檢查日期：2026-12-02。
- Pi，[`v1.7.0` 的 Extensions 指南](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/extensions.md)，檢查日期：2026-12-02。
- Pi，[`v1.7.0` 工作階段管理器](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/session-manager.ts)，檢查日期：2026-12-02。
