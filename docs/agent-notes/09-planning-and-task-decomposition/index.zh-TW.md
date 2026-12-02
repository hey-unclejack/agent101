# 規劃與任務拆解

*Uncle Jack 的 Agent 筆記 · 更新於 2026-12-01 · 約 8 分鐘*

待辦清單不會替 Agent 把工作做完。它的作用是讓工作更容易檢視、更新和確認。這改變了我對 Agent 規劃的看法：計畫需要有地方保存，但必須和實際執行工作的工具分開。

<!-- lesson-layer: plain -->

## 一個要求，幾個步驟

我們繼續用 Northstar Books 求職助理當例子。假設我請它比較一則已儲存的 Customer Support Associate 職缺與我的偏好——台北或遠端，最好是日班——再草擬一段簡短的應徵說明。我另外加上一項限制：不要送出。

這則虛構職缺位於台北，要求至少 1 年客服經驗。我的要求中提到，我有 3 年客服經驗。這些條件看起來符合。但職缺沒有提到工時，所以助理無法判斷它是不是日班。

助理讀取職缺後，可以先列出一份計畫，讓這個資訊缺口清楚可見：

<!-- visual-id: job-search-plan-fields -->
| 任務與所需資料 | 符合什麼條件才算完成 | 查詢後的狀態 |
|---|---|---|
| 讀取職缺和使用者要求 | 記下地點、經驗要求，以及缺少的資訊。 | 已完成 |
| 比較已確認的條件（需要職缺和使用者要求） | 每項條件都標記為符合、不符合或未知，並註明來源。 | 進行中 |
| 草擬簡短的應徵說明（需要比較結果） | 只使用已確認的事實，並保留為草稿。 | 尚未開始 |
| 檢查草稿（需要草稿和原始要求） | 內容有事實依據，而且沒有送出。 | 尚未開始 |

這張表不只是提醒助理「處理求職」。它也指出下一步需要什麼，以及要看到什麼證據才能算完成。職缺沒有寫工時，助理就可以把時段符合度標為未知，繼續處理已能確認的部分。它不該把「偏好日班」悄悄改寫成「這份工作是日班」。

計畫會影響助理接下來做什麼，但不會替它完成任何步驟。另一個工具負責讀取職缺；模型根據結果進行比較和草擬說明。計畫是工作進度的可見紀錄，不能代替實際工作。

## 不必每個要求都列清單

如果我只問一則已儲存職缺的截止日期，直接查詢就夠了。列計畫只會增加程序，並不會讓答案更清楚。當一項要求需要多個動作或資料，尤其後續步驟要依據前一步的結果時，規劃才有幫助。

我也不會把勾選完成當成證明。「讀取職缺」只有在職缺資料真的取回後才算完成；「檢查草稿」只有在內容已和現有事實比對後才算完成。模型可能錯誤更新清單，所以結果仍需要證據。

這裡也要守住權限界線：我的要求是準備草稿，不是送出應徵資料。計畫多了幾個步驟，不代表助理就多了權限。涉及重要後果的操作仍要經過第 8 章介紹的權限檢查。

<!-- lesson-layer: advanced -->

## 讓計畫有地方保存

Harness（負責協調模型請求、工具呼叫與結果回傳的應用程式邏輯）可以提供像 `todo_write` 這樣的規劃工具，讓模型建立或替換一份包含任務和狀態的清單。另一個工具負責查詢職缺。它們可以同時出現在工具清單中，但職責不同：`todo_write` 更新規劃狀態；`search_saved_job` 回傳職缺資料。

下面的互動流程沿用 Northstar 求職例子。模型先呼叫規劃工具記下計畫；查詢工具回傳的職缺沒有列出工時；模型再更新計畫，接著草擬說明。應徵資料仍是草稿，沒有送出。

```mermaid
sequenceDiagram
    %% visual-id: planning-tool-and-action-tool
    accTitle: 規劃工具和求職查詢工具的職責不同
    accDescr: 使用者請 Agent 比較已儲存職缺並準備一份不送出的草稿。模型透過 todo_write 請應用程式保存初始計畫。應用程式更新暫存計畫並將狀態回傳給模型。模型另外請求查詢已儲存的職缺。應用程式讀取職缺並回報沒有列出工時。模型透過 todo_write 傳送修訂後的計畫。應用程式將更新後的狀態回傳給模型，接著模型草擬說明。Agent 回傳草稿並註明工時符合度未知，沒有送出應徵資料。
    actor Person as 使用者
    participant Agent as Agent 應用程式
    participant Model as 模型
    participant Plan as 暫存計畫
    participant Jobs as 已儲存職缺
    Person->>Agent: 比較職缺並草擬說明，不要送出
    Agent->>Model: 傳送要求和可用工具
    Model->>Agent: todo_write(初始任務清單)
    Agent->>Plan: 驗證並替換任務狀態
    Plan-->>Agent: 目前任務與狀態
    Agent-->>Model: 規劃工具結果
    Model->>Agent: search_saved_job(title)
    Agent->>Jobs: 讀取已儲存的職缺
    Jobs-->>Agent: 位於台北，未列出工時
    Agent-->>Model: 查詢結果
    Model->>Agent: todo_write(修訂後的任務清單)
    Agent->>Plan: 驗證並替換任務狀態
    Plan-->>Agent: 更新後的任務與狀態
    Agent-->>Model: 修訂後的計畫工具結果
    Model-->>Agent: 草擬說明，工時符合度未知
    Agent-->>Person: 回傳草稿，不送出
```

規劃工具不會查職缺、做比較或寫應徵說明。它接收清單並把目前狀態回傳給模型。任務標為 `completed` 也仍需要實際結果支持；清單本身無法驗證結果。

## 一次加入一項新責任

本機範例只聚焦第 9 章新增的部分。它使用預先準備的工具請求，確保結果可重現，也不需要 API key。程式會實際驗證、保存並呈現任務狀態；預先準備的請求只是模擬模型可能送出的內容，並沒有驗證實際模型能不能做好規劃。

首先，應用程式需要一個地方保存目前計畫。這個管理器會先驗證整份替換清單，再更改目前狀態。如果新清單格式不正確，舊計畫會保留下來。

```python
--8<-- "agent-notes/09-planning-and-task-decomposition/example/todo_write.py:task-state"
```

在這個循序執行的例子中，管理器最多只允許一項任務處於 `in_progress`。這是示範中的設計選擇，不是每個 Agent 都必須遵守的規則；能安全平行處理獨立工作的系統可能需要不同狀態。

接著，應用程式提供一個更新計畫的 handler。它接收模型提出的清單，請管理器驗證，再回傳呈現後的狀態。

```python
--8<-- "agent-notes/09-planning-and-task-decomposition/example/todo_write.py:todo-write-handler"
```

這個 handler 和已儲存職缺的查詢 handler 分別註冊。從程式碼可以看到責任的區別：一個工具更新任務清單，另一個工具讀取職缺資料。分派程式只依照模型要求選擇 handler，再回傳結果。

接下來是求職情境專用的查詢函式。它讀取 Northstar 的範例資料，不會更新計畫。把這個小型 adapter 分開，能讓共用的任務管理器更容易辨認。

```python
--8<-- "agent-notes/09-planning-and-task-decomposition/example/todo_write.py:job-search-handler"
```

```python
--8<-- "agent-notes/09-planning-and-task-decomposition/example/todo_write.py:plan-tool-dispatch"
```

示範程式先送出預先準備的初始計畫請求，再透過另一個動作工具查詢職缺，最後送出修訂後的計畫，把缺少的工時資訊標為未知。它展示的是真正執行於本機的狀態更新，不是一次即時 Agent 對話。

```python
--8<-- "agent-notes/09-planning-and-task-decomposition/example/todo_write.py:plan-update-demo"
```

這和 [shareAI-lab 的 `s05_todo_write`](https://github.com/shareAI-lab/learn-claude-code/blob/448c75bb596917ad196cc1fb7558f459c5c50fdd/s05_todo_write/README.md) 有相似之處：它的 `todo_write` handler 更新並回傳任務狀態，其他工具則執行工作。該版本也限制最多 20 項、同一時間只允許一項進行中，並在連續 3 輪工具呼叫都沒有呼叫 `todo_write` 時加入提醒。這些是該版本 Harness 的設計選擇，不是 Agent 的通用規則。本章只參考「規劃狀態與實際執行分開」的概念，不照搬它的 coding agent 工具或整套 Harness。[原始程式碼](https://github.com/shareAI-lab/learn-claude-code/blob/448c75bb596917ad196cc1fb7558f459c5c50fdd/s05_todo_write/code.py) 固定在 commit `448c75bb596917ad196cc1fb7558f459c5c50fdd`，檢查日期為 2026-12-01。

本範例只保留本章需要的責任。它不呼叫模型、不強制檢查任務依賴或完成證據，計畫也只存在於記憶體中。表格說明一份可用的計畫需要哪些內容；程式則示範應用程式如何保存和回傳進度。第 10 章會處理更長對話中的資訊管理問題。

完整範例需要 Python 3.10 或更新版本，請查看[範例說明](example/README.zh-TW.md)：

```bash
cd docs/agent-notes/09-planning-and-task-decomposition/example
python3 todo_write.py
python3 -m unittest -v
```

測試會確認更新會替換目前計畫、格式錯誤時保留舊狀態，以及規劃 handler 和職缺查詢 handler 各自負責不同工作。這些檢查驗證的是本機應用程式，不是模型的規劃能力。你也可以下載 [`todo_write.py`](example/todo_write.py)。

??? note "完整可執行程式"

    ```python
    --8<-- "agent-notes/09-planning-and-task-decomposition/example/todo_write.py:complete-program"
    ```

我現在會把計畫看成 Harness 中一小塊可檢視的狀態：它讓 Agent 記下自己提出了哪些步驟，以及哪些步驟被標示為完成。實際工作仍由工具執行；判定完成仍要看證據。

## 參考資料

- Wang 等人，[Plan-and-Solve Prompting](https://aclanthology.org/2023.acl-long.147/)，ACL 2023；檢查日期：2026-12-01。研究結果僅適用於該論文測試的模型、任務和基準。
- Yao 等人，[ReAct: Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629)，2022；檢查日期：2026-12-01。這項研究交錯使用動作與觀察，但不保證計畫正確。
- shareAI-lab，[`s05_todo_write` 文章](https://github.com/shareAI-lab/learn-claude-code/blob/448c75bb596917ad196cc1fb7558f459c5c50fdd/s05_todo_write/README.md)與[原始程式碼](https://github.com/shareAI-lab/learn-claude-code/blob/448c75bb596917ad196cc1fb7558f459c5c50fdd/s05_todo_write/code.py)，commit `448c75bb596917ad196cc1fb7558f459c5c50fdd`；檢查日期：2026-12-01。
