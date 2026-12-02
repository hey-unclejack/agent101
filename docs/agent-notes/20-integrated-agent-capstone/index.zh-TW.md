# 20. 整合 Agent 專題

*Uncle Jack 的 Agent 筆記 · 資料查閱日期：2026-12-02 · 約 8 分鐘*

**好的整合範例不必用上課程中的每一種模式，而是讓系統的各部分各自負責適合
的工作。** 我用一個熟悉的求職情境，看看這些設計如何接在一起。

<!-- lesson-layer: plain -->

## 先把工作範圍說清楚

Northstar Books 想做一個小助手，協助求職者搜尋台北的兼職工作。一筆職缺有列出
班別，另一筆沒有。助手可以搜尋職缺並說明資料上寫了什麼，但不能自行補上沒有
提供的細節，也不該代替求職者投遞履歷。

比起直接說「加一個 Agent」，我會先問：讀者需要什麼資訊、我們手上有哪些資料，
以及哪個決定應該留給正在找工作的人。

這個範例中，模型可以選擇搜尋方式，並摘要收到的職缺資料。小型應用程式提供一個
唯讀工具，供模型查詢本機的範例職缺目錄。實際執行時，應用程式會將你輸入的文字
和查到的虛構職缺傳給 OpenAI。職缺目錄與候選清單（shortlist）儲存在你的電腦上，
你選擇儲存的 ID 和確認回覆也由本機程式處理。請使用不含個人資料的範例請求。

搜尋結束後，應用程式會顯示實際回傳的職缺 ID。讀者選擇其中一個 ID，程式再
詢問一次，才會把它加入候選清單。模型取得的工具只有唯讀搜尋。

最後這一步很簡單：按 Enter 或回答「否」，就不會儲存。若輸入的 ID 沒有出現在
顯示的結果中，程式會拒絕。只有 ID 確實存在，而且讀者明確同意，候選清單才會
改變。

## 從小設計開始也是設計選擇

我可以加入記憶、多個 Agent，或連接求職網站。對這個範圍很窄的請求來說，這些
都會增加變動因素，卻沒有直接幫助。搜尋可以使用本機範例資料，求職者只需要處理
這一筆請求，也不需要另一個 Agent 代做不同工作。

Skills 和 MCP 也是同樣的道理。如果助手需要在多種任務中重複使用一套流程，Skills
的可重用指示可能有幫助。如果助手必須連到另一個服務，MCP 連線可能有幫助。但要
搜尋三筆本機範例，兩者都不是必要條件。第 19 章討論原型變成線上服務時要面對
的問題。本章的終端機程式在你的電腦上執行，並使用遠端模型。

這裡真正需要整合的內容少得多：一個模型循環、一個唯讀工具、寫入本機資料前由
應用程式負責檢查，以及涵蓋允許和拒絕路徑的測試。重點不是展示一堆元件，而是
讓系統的界線容易理解。

## 哪些事仍由讀者決定？

模型建議下一步，和程式有權執行下一步，是兩件不同的事。在這裡，模型可以要求
應用程式搜尋。因為程式已註冊這個工具，搜尋由程式執行。但模型不能要求程式儲存
職缺；讀者必須先選擇結果並確認本機資料變更。

當系統可以準備資訊，但重要決定仍應由人負責時，這種設計就有用。不過這只是本機
示範：終端機提示並不是適用於團隊或公開服務的安全核准系統。職缺是虛構資料，
不是從真實求職網站取得。即時模型的回答仍可能出錯，讀者應先對照程式顯示的
職缺資料再採取行動。

本課程可以帶走的原則很簡單：從使用者的目標開始，只提供模型完成工作所需的
能力，讓應用程式負責驗證和副作用，並測試這些界線。其他功能可以等到任務真的
需要時再加入。

<!-- lesson-layer: advanced -->

## 沿著程式看清楚界線

應用程式有兩條路徑。第一條讓 Agent 讀取符合條件的本機職缺。第二條在 Agent
回覆後才開始：讀者選擇顯示過的 ID，程式驗證後，再透過另一個確認步驟才寫入。
模型無法略過這個寫入關卡。

<div class="agent101-flow-comparison" markdown="1">

<div class="agent101-flow-panel" markdown="1">

#### 搜尋循環

```mermaid
flowchart TD
    %% visual-id: capstone-job-search-loop
    accTitle: 求職請求的 Agent 搜尋循環
    accDescr: 讀者輸入求職條件。第一次模型請求必須使用唯一可用的工具。應用程式檢查搜尋參數、讀取符合條件的本機範例職缺，再把結果傳回模型。模型可以再次要求搜尋，也可以回傳最終答案。
    Start([讀者輸入求職條件]) --> Ask[第一次模型請求必須搜尋]
    Ask --> Validate[驗證搜尋參數]
    Validate --> Search[搜尋本機範例資料]
    Search --> Return[把資料回傳模型]
    Return --> More{後續請求是否要再搜尋？}
    More -- 是 --> Validate
    More -- 否 --> Answer([顯示最終答案])
```

</div>

<div class="agent101-flow-panel" markdown="1">

#### 讀者選擇是否儲存

```mermaid
flowchart TD
    %% visual-id: capstone-shortlist-approval
    accTitle: Agent 回答後由讀者決定是否儲存候選職缺
    accDescr: 顯示最終答案後，讀者可以略過儲存、輸入未出現在搜尋結果中的 ID 並被程式拒絕，或選擇搜尋結果中的 ID。應用程式會在寫入前詢問是否確認。讀者拒絕時資料不變；只有 ID 有效且讀者明確同意，程式才會寫入本機候選清單。
    Answer([顯示最終答案]) --> Choose{讀者是否輸入要儲存的 ID？}
    Choose -- 否，略過 --> Skip([候選清單不變])
    Choose -- 是 --> Valid{ID 是否在搜尋結果中？}
    Valid -- 否 --> Reject([拒絕 ID；不寫入])
    Valid -- 是 --> Confirm{讀者是否確認儲存？}
    Confirm -- 否 --> Skip
    Confirm -- 是 --> Write[把 ID 加入本機候選清單]
    Write --> Saved([候選清單已更新])
```

</div>

</div>

回傳箭頭就是 Agent Loop（Agent 循環）：搜尋結果回來後，模型可以再要求搜尋，
也可以產生答案。
第一次搜尋是必要的，因為程式把 `tool_choice` 設成 `required`，而目前唯一可用的
工具是 `search_jobs`。後面兩個決定則由讀者和應用程式負責；它們不是模型未經檢查
就進行寫入。

## 把程式拆成幾個小步驟

可執行範例延續第 6 章的求職情境。程式在你的電腦上查詢資料，並透過
OpenAI Responses API 向模型送出請求。模型會收到一份嚴格的函式 schema，
也就是工具允許的輸入格式。[OpenAI 工具使用指南](https://developers.openai.com/api/docs/guides/tools)。

首先，應用程式定義有哪些資料，以及它接受什麼搜尋條件。班別可能沒有提供，所以
本機資料把這個欄位保留為 `None`，而不是自行填入。

```python
--8<-- "agent-notes/20-integrated-agent-capstone/example/capstone.py:catalog-and-tool"
```

注意，模型沒有 `save_shortlist` 工具。模型回覆後，應用程式會請讀者選擇結果。
接下來的函式會確認 ID 確實出現在搜尋結果中，並在開啟本機檔案寫入前，先詢問
讀者是否同意。

```python
--8<-- "agent-notes/20-integrated-agent-capstone/example/capstone.py:approval-gate"
```

Agent Loop 是一種循環：模型收到搜尋結果後，可以繼續要求下一步，直到產生最終
答案或達到停止條件。這個 loop 不需要知道「職缺」是什麼。它收到模型請求後，
把已註冊的搜尋工作交給應用程式執行，再把結果送回模型。Provider adapter
（供應商轉接器）是一個在 loop 內部資料格式與供應商 API 格式之間轉換的小函式，
負責把這些步驟接到 Responses API。

```python
--8<-- "agent-notes/20-integrated-agent-capstone/example/capstone.py:agent-loop"
```

假設你輸入「找出台北的兼職工作」，模型要求搜尋地點為 `"Taipei"`、聘用類型為
`"part-time"` 的職缺。這條路徑會透過 API 傳送下列資料。

| 模型請求 | 應用程式傳給 OpenAI 的資料 |
| --- | --- |
| 第一次請求 | `input` 裡的使用者輸入、模型名稱、範例指示和 `search_jobs` schema。這次請求要求模型呼叫工具，並關閉平行工具呼叫。 |
| 本機搜尋後的請求 | 上一次的回應 ID、模型名稱、範例指示和工具 schema。這次也關閉平行工具呼叫。`input` 這次帶的是一筆 `function_call_output`，包含工具呼叫 ID 和 `output` 字串，字串內是符合條件的職缺 JSON。每筆職缺都有 `id`、`title`、`company`、`location`、`job_type` 和 `schedule`。這組條件會找到 NS-101 和 HW-207，其中 HW-207 的班別為 `null`。 |

如果接下來直接回覆，這條路徑會送出兩次模型請求。每多搜尋一次就多送出一次請求，
整個 loop 上限為四次。之後才會顯示候選清單的儲存提示，由本機程式處理選取的 ID
和確認回覆。

完整程式把搜尋、loop 和模型結束後的確認提示接在一起。取得
[`capstone.py`](example/capstone.py) 和 [`requirements.txt`](example/requirements.txt)
後，依照[設定與驗證指令](example/README.zh-TW.md)操作。

??? note "完整可執行程式"

    ```python
    --8<-- "agent-notes/20-integrated-agent-capstone/example/capstone.py:complete-program"
    ```

## 測試能證明什麼？

測試使用預先準備的模型回合，因此不需要 API key 或網路。測試會檢查搜尋結果能
回到下一個模型回合；程式會拒絕未知工具、多餘的搜尋參數和未顯示過的 ID；讀者
拒絕時，候選清單也不會改變。核准測試寫入的是暫存資料夾。

這些測試能確認應用程式在指定案例下的行為，但無法證明即時模型每次都會選對搜尋
條件、準確摘要每筆職缺，或找到目前真實的工作機會。如果模型在即時執行中出現
令人意外的結果，我會新增具代表性的測試案例，並查看該次執行的 trace
（執行追蹤）。OpenAI
目前的指南也把答案和行為的重複測試，與用來調查單次執行的 trace 分開說明
([Evaluate agent workflows](https://developers.openai.com/api/docs/guides/agent-evals))。
本範例只做本機驗證，沒有加入正式環境的 trace recorder。

[範例 README](example/README.zh-TW.md) 列出 Python 版本、安裝方式、環境變數、指令、
預期行為和限制。即時請求可能產生 API 費用。即使模型請求是真的，範例職缺仍是
虛構資料。

## 參考資料

- OpenAI，[Agents SDK Quickstart](https://developers.openai.com/api/docs/guides/agents/quickstart)，查閱日期：2026-12-02。
- OpenAI，[Using tools](https://developers.openai.com/api/docs/guides/tools)，查閱日期：2026-12-02。
- OpenAI，[Guardrails and human review](https://developers.openai.com/api/docs/guides/agents/guardrails-approvals)，查閱日期：2026-12-02。
- OpenAI，[Evaluate agent workflows](https://developers.openai.com/api/docs/guides/agent-evals)，查閱日期：2026-12-02。
- OpenAI，[GPT-5.4 mini model](https://developers.openai.com/api/docs/models/gpt-5.4-mini)，查閱日期：2026-12-02。
