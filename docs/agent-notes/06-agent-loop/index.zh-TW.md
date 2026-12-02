# Agent Loop

*Uncle Jack 的 Agent 筆記 · 更新於 2026-12-02 · 正文約 8 分鐘，另計範例操作時間*

模型可以用一次回覆摘要職缺。但如果我問「我收藏了哪個職缺」，答案在應用程式保存的清單裡，模型自己看不到。應用程式必須讓模型提出查詢、執行查詢，再把結果交回去。

第 5 章中，我請模型摘要一則虛構職缺：Northstar Books 的 Customer Support Associate。現在我想知道自己收藏的是哪家公司、工作地點在哪裡。這個小小的差別——答案來自應用程式保存的資料，而不是提示詞裡的資料——就是一次模型呼叫變成 loop 的原因。

<!-- lesson-layer: plain -->

## 模型提出請求，應用程式負責查詢

應用程式先把問題交給模型。模型可能會要求搜尋收藏職缺。這個請求本身不是搜尋，就像請人查看文件櫃一樣：提出請求的人還沒有打開抽屜。

接著，應用程式執行搜尋，把結果交回模型。模型才能根據結果回答。整個循環很簡單：提出請求、執行要求的工作、交回結果，讓模型繼續回應。

有時模型不需要查詢就能回答；有時搜尋不到符合條件的職缺。這兩種情況都需要有結束方式。應用程式也要設定次數上限，避免流程不斷提出更多請求。

當答案依賴應用程式保存的資料，例如收藏職缺清單，這種做法就很有用。但 loop 不會自動更新舊資料，也不保證模型會提出正確的查詢或正確描述結果。搜尋由應用程式執行，何時停止也由應用程式決定。

## 一次請求、一段交接、一個停止條件

第一個問題會區分模型是否提出工作請求。若沒有，應用程式會顯示模型回傳的文字，或回報模型沒有提供答案。若有工作請求，應用程式會先檢查請求次數上限，再決定是否執行。

```mermaid
flowchart TD
    %% visual-id: agent-loop-job-search
    accTitle: 求職助手的 loop 如何繼續或停止
    accDescr: 使用者詢問收藏的職缺。應用程式請模型回覆。如果模型提出工作請求，應用程式會檢查是否已達請求上限。若還能繼續，應用程式就搜尋收藏職缺、把結果交回模型，再請模型回覆。若已達上限，應用程式會回報流程停止且尚未收到最終答案。如果模型沒有提出工作請求，應用程式會顯示模型回傳的最終文字，或回報模型沒有提供答案。
    start([使用者詢問收藏的職缺]) --> ask[請模型提供下一個回應]
    ask --> operation{模型是否提出工作請求？}
    operation -->|是| limit{是否已達請求上限？}
    limit -->|否| search[搜尋應用程式的收藏職缺清單]
    search --> result[把查詢結果交回模型]
    result --> ask
    limit -->|是| stop[回報流程停止，尚未取得答案]
    operation -->|否| answer{模型是否回傳最終文字？}
    answer -->|是| show[向使用者顯示答案]
    answer -->|否| empty[回報模型沒有提供答案]
```

重點是各自負責的工作：模型可以提出請求，但由應用程式執行、回傳結果，並設定停止條件。

<!-- lesson-layer: advanced -->

## 讓 loop 可以重複使用

Loop 不應該認識職缺資料或綁定特定模型服務。它會收到兩個函式：一個詢問模型的下一個回應，另一個執行模型要求的工作。把函式交給程式的另一部分，讓對方之後需要時呼叫，這種函式常稱為 **callback**。

首先，範例用一種簡單格式表示模型回應和工作請求。Loop 使用這個共用格式，不必知道各家服務使用哪些欄位：

```python
--8<-- "agent-notes/06-agent-loop/example/agent_loop.py:turn-types"
```

Loop 先詢問模型。若收到最終答案，就結束；若收到工作請求，就交給提供的執行函式，並在下一次詢問模型時附上結果。請求次數上限則避免流程一直重複：

```python
--8<-- "agent-notes/06-agent-loop/example/agent_loop.py:agent-loop"
```

OpenAI adapter 會在共用格式與 Responses API 之間轉換。例如，它會讀取服務回傳的 function-call 項目，並確認結果對應到哪一項請求。其他服務可能使用不同欄位或對話格式。（[OpenAI Function calling](https://developers.openai.com/api/docs/guides/function-calling)、[Responses API conversation state](https://developers.openai.com/api/docs/guides/conversation-state)，查閱日期：2026-12-01。）

```python
--8<-- "agent-notes/06-agent-loop/example/agent_loop.py:openai-adapter"
```

應用程式的工作會搜尋兩則虛構的收藏職缺，只回傳符合條件的職稱、公司和地點。它不會代替使用者投履歷，也不會聯絡雇主：

```python
--8<-- "agent-notes/06-agent-loop/example/agent_loop.py:job-search-adapter"
```

可用 [`agent_loop.py`](example/agent_loop.py) 和 [`requirements.txt`](example/requirements.txt)，依照[安裝與執行說明](example/README.zh-TW.md)操作。即時範例需要 Python 3.10 以上版本、`openai==3.60.0`、網路連線和 `OPENAI_API_KEY`。一次執行可能送出多次模型請求，並依 token 用量產生費用。離線測試用預先準備的回應來檢查應用程式如何交接結果。至於即時模型會不會選擇搜尋、能不能正確描述虛構的職缺資料，要另外驗證。

??? note "完整可執行程式"

    ```python
    --8<-- "agent-notes/06-agent-loop/example/agent_loop.py:complete-program"
    ```

第 7 章會加入更多具名工作，並說明應用程式如何把每項請求接到可執行的工作。若想從原始碼了解 Pi 的實作，可以接著讀[拆解 Pi 的 Agent Loop（選讀）](advanced-pi-1-loop-boundary.zh-TW.md)。目前先記住這個可重複使用的想法：**詢問模型、由應用程式執行模型要求的工作、交回結果，收到答案或達到請求上限時停止。**

## 參考資料

- OpenAI，[Function calling](https://developers.openai.com/api/docs/guides/function-calling)，查閱日期：2026-12-01。
- OpenAI，[Conversation state](https://developers.openai.com/api/docs/guides/conversation-state)，查閱日期：2026-12-01。
- OpenAI，[GPT-5.4 mini model](https://developers.openai.com/api/docs/models/gpt-5.4-mini)，查閱日期：2026-12-01。
- OpenAI，[`openai-python` v3.60.0](https://github.com/openai/openai-python/releases/tag/v3.60.0)，發布於 2026-11-26；查閱日期：2026-12-01。
- Anthropic，[How tool use works](https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works)，查閱日期：2026-12-01。
