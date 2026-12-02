# 09.（選讀）拆解 TodoWrite 的實作

*Uncle Jack 的 Agent 筆記 · 更新於 2026-12-02 · 約 6 分鐘*

第 9 章的求職助理會列出幾個步驟，但清單不會替它查職缺或寫應徵說明。我想看看真實的 Harness 如何把這兩件事分開。這次我讀的是 shareAI-lab 程式開發 Agent 專案中的一份實作，固定在 commit `448c75bb596917ad196cc1fb7558f459c5c50fdd`。

<!-- lesson-layer: plain -->

## 待辦清單能提醒，但不會代替工作

在 Northstar Books 的例子裡，助理實際取得職缺後，可以把「讀取收藏的職缺」標記為完成。另一個工具負責查詢；待辦清單只記錄步驟和狀態。

原始程式中的程式開發 Agent 也用一個名為 `todo_write` 的工具來處理規劃。模型可以透過它建立或更新清單，真正執行工作的仍是原本的工具。這個版本還多做一件事：連續 3 輪工具呼叫都沒有執行 `todo_write`，Harness 就會傳一則提醒給模型，請它更新待辦事項。這是這個版本的設計，不是所有 Agent 都必須遵守的規則。[原始課程說明了這項改動](https://github.com/shareAI-lab/learn-claude-code/blob/448c75bb596917ad196cc1fb7558f459c5c50fdd/s05_todo_write/README.md?plain=1#L25-L29)。

提醒可以讓模型再次看到計畫，但不能強迫它遵守，也不能代替它執行缺少的步驟，更不能證明已完成的工作正確。如果只想理解規劃的核心概念，讀完第 9 章即可。這篇選讀則會看看一個實際實作如何把規劃工具接進程式開發 Agent。

<!-- lesson-layer: advanced -->

## Prompt 提出要求，工具保存狀態

第一個改動是系統 Prompt 增加一項指示：處理多步驟任務前，先使用 `todo_write` 列計畫，並隨進度更新狀態。這會告訴模型專案希望它怎麼做，但仍然只是一項指示，無法保證模型一定會呼叫工具。[Prompt 的改動在這裡](https://github.com/shareAI-lab/learn-claude-code/blob/448c75bb596917ad196cc1fb7558f459c5c50fdd/s05_todo_write/code.py#L56-L60)。

任務狀態由 `TodoManager` 保存。它的 `update` 方法先把字串輸入轉成清單，再檢查每個項目。管理器會拒絕空白文字和不支援的狀態；如果輸入沒有狀態，管理器會預設為 `pending`。不過，工具 schema 將文字和狀態都列為必填欄位。清單最多 20 項，而且最多只能有一項標記為 `in_progress`。管理器會先建立一份通過驗證的新清單，確認全部正確後才替換目前狀態，再將狀態呈現出來。這樣一來，清單中只要有一個項目不正確，就不會只更新一部分。[固定版本中的管理器、驗證和呈現程式碼在這裡](https://github.com/shareAI-lab/learn-claude-code/blob/448c75bb596917ad196cc1fb7558f459c5c50fdd/s05_todo_write/code.py#L121-L177)。

接著，handler 會把呈現後的清單印在終端機，並把它當作工具結果回傳。模型因此能在下一輪看到剛更新的任務狀態。管理器只保存任務文字和狀態，不會驗證求職查詢是否真的執行，也不會檢查草稿是否有證據支持。狀態是模型送來的紀錄，不是工作已完成的獨立證明。[handler 在這段原始程式碼的末端](https://github.com/shareAI-lab/learn-claude-code/blob/448c75bb596917ad196cc1fb7558f459c5c50fdd/s05_todo_write/code.py#L183-L189)。

## 新工具沿用原本的呼叫路徑

`TOOLS` 清單描述 `todo_write` 及其 `todos` 輸入；`TOOL_HANDLERS` 則把這個名稱接到 `run_todo_write`。它和程式開發 Agent 的其他工具走同一條分派路徑，沒有另外發明一套執行方式。[工具 schema 和 handler 註冊在這裡](https://github.com/shareAI-lab/learn-claude-code/blob/448c75bb596917ad196cc1fb7558f459c5c50fdd/s05_todo_write/code.py#L202-L210)。

原始程式在工具 schema 和管理器驗證中都寫了 20 項上限。我把這看成一個實用提醒：即使 schema 已描述輸入格式，應用程式收到資料時仍可再檢查一次。原始程式碼有兩處檢查，但作者沒有說明重複設定的原因。

## 連續 3 輪後，送出一則提醒

Loop 會計算距離上一次呼叫 `todo_write` 經過幾輪工具呼叫。它會檢查整批工具呼叫：當輪只要有一個 `todo_write` 呼叫通過工具前置檢查，計數就歸零，否則加 1。累積到 3 輪時，Harness 會在回傳給模型的結果中加上一段文字提醒，然後重設計數器。即使工具回傳驗證錯誤，計數仍會歸零。[計數器與提醒邏輯在這段 Loop 程式碼中](https://github.com/shareAI-lab/learn-claude-code/blob/448c75bb596917ad196cc1fb7558f459c5c50fdd/s05_todo_write/code.py#L317-L346)。

這則提醒是模型下一輪會收到的訊息，工具仍可照常執行，模型也可以繼續處理工作。我把這段文字理解成提示。

`rounds_since_todo` 在 `agent_loop` 函式內建立，因此新的使用者請求再次呼叫這個函式時，計數會重新開始。待辦清單則由模組層級的 `TodoManager` 保存在記憶體中；程式執行期間會保留，程式關閉後就不在了。這些都是這份實作的邊界，不代表每種待辦清單都如此運作。[計數器初始化](https://github.com/shareAI-lab/learn-claude-code/blob/448c75bb596917ad196cc1fb7558f459c5c50fdd/s05_todo_write/code.py#L296-L300) · [模組層級的清單管理器](https://github.com/shareAI-lab/learn-claude-code/blob/448c75bb596917ad196cc1fb7558f459c5c50fdd/s05_todo_write/code.py#L180-L189)

## 哪些地方值得參考？

我會保留這種責任分工：一個 handler 更新可檢視的計畫，其他 handler 執行清單上的工作。我也會把更新後的清單回傳，讓模型看見自己剛改了什麼。

但我不會沒有理由就照搬 20 項上限、一次只允許一項任務進行中，或 3 輪提醒門檻。它們是這個 commit 的設計選擇。任務真正完成時，我仍會檢查實際結果。清單讓工作路線更容易檢視；證據才能說明工作是否真的完成。

第 9 章的[本機可執行範例](example/README.md)示範如何更新任務狀態，不需要連接即時模型，也不會執行 Shell 工具。這篇選讀則補充一個較完整的程式開發 Agent，如何把規劃工具接上分派和 Loop 提醒。它無法證明模型會規劃得好、每次都正確更新狀態，或正確完成工作。第 10 章會再談如何管理較長互動中的資訊。

## 參考資料

- shareAI-lab，[`s05_todo_write` 課程說明](https://github.com/shareAI-lab/learn-claude-code/blob/448c75bb596917ad196cc1fb7558f459c5c50fdd/s05_todo_write/README.md)，commit `448c75bb596917ad196cc1fb7558f459c5c50fdd`；檢查日期：2026-12-02。
- shareAI-lab，[`s05_todo_write/code.py`](https://github.com/shareAI-lab/learn-claude-code/blob/448c75bb596917ad196cc1fb7558f459c5c50fdd/s05_todo_write/code.py)，同一 commit；檢查日期：2026-12-02。
