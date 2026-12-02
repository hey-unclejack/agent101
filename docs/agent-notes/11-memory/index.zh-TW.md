# 記憶

*Uncle Jack 的 Agent 筆記 · 更新於 2026-12-01 · 約 8 分鐘*

「下次還要再說一次嗎？」好的記憶能讓 Agent 把挑選過的資訊帶到之後的工作階段。重點不只是把資訊存起來，還要在需要時找回來，並且能在資訊不再適用時修正它。

<!-- lesson-layer: plain -->

## 昨天的偏好，今天也派得上用場

繼續使用 Northstar Books 求職助理作為例子。在某次對話中，我告訴它：「請記住，我偏好在台北或遠端工作，工時希望是白天。」之後的另一個工作階段，我請它依照我的偏好比較一份已保存的職缺。

如果 Northstar 只有這次的新要求，我可能得再說一次。但它不必把之前的整段對話都交給模型。它可以保留一則簡短的偏好紀錄，在之後比較工作時，再把這則紀錄放進新的請求。

這就是一種簡單的 **Agent 記憶（memory）**：系統從先前互動中挑選資訊並保留下來，讓之後的任務有機會使用。原始對話可以繼續留在逐字紀錄裡；但未來的任務只有在系統找得到、也確實使用相關資訊時，才會從中受益。

<!-- visual-id: memory-across-sessions -->
```mermaid
sequenceDiagram
    %% visual-id: memory-across-sessions
    accTitle: 保存的偏好如何進入之後相關的請求
    accDescr: 在較早的工作階段中，使用者請 Northstar 記住工時偏好。應用程式將偏好、來源和更新時間存入記憶儲存區。之後的另一個工作階段中，使用者請 Northstar 依照偏好比較一份職缺。應用程式取回相關的已保存偏好，並將它與目前的要求一起送給模型。模型把比較結果交回應用程式，再由應用程式回覆使用者。
    actor User as 使用者
    participant App as Northstar 助理
    participant Store as 記憶儲存區（Memory store）
    participant Model as 模型
    User->>App: 請記住我偏好白天工作
    App->>Store: 保存偏好、來源和更新時間
    Store-->>App: 已保存
    Note over User,Model: 之後的另一個工作階段
    User->>App: 請依照我的偏好比較這份職缺
    App->>Store: 取回此使用者的工時偏好
    Store-->>App: 偏好、來源和更新時間
    App->>Model: 目前要求 + 相關偏好
    Model-->>App: 職缺比較結果
    App-->>User: 回覆比較結果
```

圖中呈現的是我想保留的差別：保存的紀錄跨過了工作階段，但只有應用程式在相關任務中取回它之後，才會進入之後的模型請求。例如，詢問書店營業時間時，就不需要取回我的求職工時偏好。

## 記憶是挑選出來的，不是 Agent 看過的一切

如果每句話都保存起來，紀錄會變得龐大，也難以信任。Northstar 可以保存我明確要求它記住的偏好，但不代表每項職缺細節、草稿或隨口一提的事都該成為永久資訊。

保存的內容也需要有清楚的範圍。「偏好在台北或遠端工作，工時希望是白天」比一大段無關對話更容易使用。知道這則紀錄來自哪裡、最後何時更新，也能幫助助理判斷它現在是否仍適用。這些細節不能證明偏好永遠不變，但能讓使用者和應用程式有線索可查。

這很重要，因為記憶可能有誤，也可能過時。Anthropic 最近描述了一個案例：Agent 曾依賴錯誤的位置紀錄，直到它回頭檢查原始工作階段的紀錄才發現問題。這只是一次觀察到的例子，不能證明 Agent 都能可靠地發現自己的錯誤。([Anthropic，〈The components of agent memory〉，發布於 2026-11-06；檢查日期：2026-12-01](https://www.anthropic.com/research/components-of-agent-memory)。)

## 記憶和縮短對話是兩件事

第 10 章討論的是：同一項工作還在進行時，下一個請求應包含哪些資訊。**Compaction（上下文壓縮）**可以摘要較早的訊息，縮短目前使用的上下文。本章問的則是：哪些資訊應該保留下來，供之後的另一項任務或工作階段使用？

這個差別很實際。對話摘要可以幫助同一份求職比較在長談之後繼續進行；保存的偏好則可以在明天比較新職缺時派上用場。兩者使用的儲存工具可能相同，但解決的問題不同。Anthropic 對 Agent 記憶的定義也將跨工作階段知識，與單次對話中的學習和 compaction 區分開來；這是該來源的說法，不是通用標準。([Anthropic，〈The components of agent memory〉，2026-11-06](https://www.anthropic.com/research/components-of-agent-memory)。)

真正有用的問題不是「助理可以存什麼？」而是「什麼資訊之後可能用得上、會用在哪種任務，以及如何確認它從哪裡來？」

<!-- lesson-layer: advanced -->

## 用一個小型儲存區看完整的記憶流程

下面的例子使用 Python 內建的 SQLite 資料庫。它是一個存在電腦上的小檔案，因此一個指令結束後，偏好仍然可以留下來，供之後的另一個指令讀取。我用一位虛構使用者和一項 Northstar 偏好示範；程式不會呼叫模型或外部服務。

首先，儲存區需要一個地方保存紀錄。每筆資料都會依使用者和 `work_hours` 這類 key 分開，同時保留來源與更新時間。同一位使用者修正該項偏好時，新值會取代舊值。

```python
--8<-- "agent-notes/11-memory/example/memory_store.py:schema-and-write"
```

使用者和 key 分開保存是有原因的。不同使用者可以有不同的 `work_hours` 偏好；資料庫裡有一項求職偏好，也不代表所有請求都會取回它。SQLite 的參數化查詢也會把資料值和執行的 SQL 指令分開。

接下來是取回資料。當要求是依照工時偏好比較一份職缺時，應用程式可以查詢這位使用者的 `work_hours` 記憶。結果也會帶回來源和更新時間，讓 harness 判斷這項資料是否適合放進模型請求，以及是否需要先向使用者確認。

```python
--8<-- "agent-notes/11-memory/example/memory_store.py:scoped-recall"
```

這項查詢是精確比對。範例不會從一句話中找出「白班」的意思、不會排列相似記憶，也不會判斷使用者原本想表達什麼。應用程式會選好相關 key，再把查到的資料和目前的要求一起交給模型。LangGraph 的文件也說明了相同的架構差異：狀態可以被保存，但要呼叫模型的節點會選擇哪些資料要放進模型輸入。LangGraph 的 API 和術語屬於該框架。([LangGraph Memory 文件](https://docs.langchain.com/oss/python/langgraph/add-memory#manage-short-term-memory)，檢查日期：2026-12-01。)

## 有用的記憶可以更新，也可以移除

假設我後來告訴 Northstar，我現在偏好晚班。用相同的使用者和 key 保存修正後，新值就會取代舊值。如果我請 Northstar 忘掉這項偏好，應用程式也能移除這筆紀錄。

```python
--8<-- "agent-notes/11-memory/example/memory_store.py:update-and-forget"
```

修正和刪除都屬於記憶設計的一部分。如果偏好變了，但舊紀錄仍繼續使用，助理可能會一直給過時的建議。如果使用者要求刪除，應用程式也不應從自己控制的另一份副本中，暗中把同一項資料再次帶回來。

完整程式把這些部分組合成一個小型命令列工具，支援 `remember`、`recall` 和 `forget`。你可以在一個程序中保存偏好，再由另一個程序取回。取得 [`memory_store.py`](example/memory_store.py) 後，依照[設定與驗證指令](example/README.zh-TW.md)操作。程式只用到標準函式庫，需要 Python 3.10 或更新版本。

```python
--8<-- "agent-notes/11-memory/example/memory_store.py:complete-program"
```

這段程式是記憶元件，不是完整的 Agent。真正的 harness 還要決定何時保存新資訊、要查哪位使用者和哪個 key、該結果是否與目前要求相關，以及是否需要讓使用者確認。框架可以提供儲存或搜尋 API，但這些決定仍然存在。例如，LangGraph 將同一個 thread 中的持續狀態，和跨工作階段使用的 store 分開。這是實用的框架做法，不是所有記憶都必須套用的分類法。([LangGraph Memory 文件](https://docs.langchain.com/oss/python/langgraph/add-memory)，檢查日期：2026-12-01。)

這個範例也有實際限制。它用 user ID 當資料庫索引，不代表它能證明使用者身分。範例沒有加密、到期機制或正式環境的存取控制。部署中的助理需要保護記憶的保存和取用；這個範例只示範保存和查詢機制。

## 記憶必須值得留下來

記憶不會自動讓 Agent 變得更聰明。保存的紀錄可能無關、過時或錯誤；紀錄太多，也會讓真正重要的細節更難找。Anthropic 最近介紹了幾種記憶層次，並報告記憶整理方式的效用會隨任務改變：連結式知識地圖對某些需要整合多份文件的問題有幫助；但對能從單一來源查到答案的問題，沒有出現相同的效益。這些結果來自作者自己的系統和評估，不能因此認定每個 Agent 都需要 wiki 或記憶階層。([Anthropic，〈The components of agent memory〉，2026-11-06](https://www.anthropic.com/research/components-of-agent-memory)。)

目前我會對每則保存的資訊確認四件事：**為什麼要留？來源是什麼？何時可能用得上？如何修正或刪除？**這幾個問題足以幫助我分辨有用的記憶和一堆舊對話。

第 12 章會介紹 Agent 可在需要時載入的重複使用指示和程序。記憶保存的是從經驗中挑選的資訊；skill 說明的是一類工作要怎麼做。

## 參考資料

- Anthropic，[〈The components of agent memory〉](https://www.anthropic.com/research/components-of-agent-memory)，發布於 2026-11-06；檢查日期：2026-12-01。
- Anthropic，[〈Effective context engineering for AI agents〉](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents)，發布於 2025-09-29；檢查日期：2026-12-01。
- LangChain，[LangGraph Memory 文件](https://docs.langchain.com/oss/python/langgraph/add-memory)，檢查日期：2026-12-01。
