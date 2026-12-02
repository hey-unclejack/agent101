# 10.（選讀）Pi 如何壓縮上下文

*Uncle Jack 的 Agent 筆記 · Pi `v1.7.0` 原始碼檢查日期：2026-12-02 · 約 7 分鐘*

主章節把「系統保存的對話」和「單次請求送給模型的資訊」分開討論。Pi 讓這個差異變得具體：它的 coding agent 可以保留工作階段紀錄，同時為後續請求組出較短的上下文。

<!-- lesson-layer: plain -->

## 請求變短，不代表工作階段消失

想像 Pi 已經協助處理一項程式工作一段時間。工作階段裡有最初的要求、後續訊息，以及工具回傳的結果。隨著工作累積，把所有內容都帶到下一次請求，可能超出模型可用的上下文範圍。

Pi 可以摘要工作階段中較早的一段，並保留較近期的部分。它會保存這份摘要，以及標記保留內容從哪裡開始的邊界。較早的紀錄仍留在工作階段資料中；下一次模型請求使用摘要和保留的紀錄，不會把先前那一大段全部重新送出。

這裡要分清楚：**compaction（上下文壓縮）會改變下一次請求使用的內容視角，不是直接刪除工作階段紀錄。** 摘要仍有代價，可能漏掉精確指令、錯誤細節，或某項決定背後的原因。如果後續仍需要該細節，系統就可能必須明確保留它，或再次查找。

以下解析限定在 Pi `v1.7.0` 的 coding agent。其他 Agent 可能使用不同的觸發條件、摘要方式或紀錄保存方式。

<!-- lesson-layer: advanced -->

## Pi 先檢查目前上下文是否接近上限

Pi 的自動處理會將目前使用的上下文，與根據模型 context window（上下文視窗）和預留空間算出的門檻比較。在 `v1.7.0` 的原始碼中，檢查條件寫成：

> `contextTokens > contextWindow - reserveTokens`

預留值用來設定 Pi 何時開始上下文壓縮，不保證會留下固定數量的輸出空間。在這個版本中，預設預留量是 16,384 tokens，而且可以調整。這個數字只描述該版本的預設值，不是所有模型或應用程式都適用的建議。Pi 也提供手動執行的 `/compact` 指令。([Pi v1.7.0 compaction 說明](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/compaction.md?plain=1#L27-L41)；[門檻實作](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/compaction/compaction.ts#L267-L269)，檢查日期：2026-12-02。)

這項檢查是有條件的。未超過門檻時，Pi 會沿用現有的上下文 projection（依工作階段目前分支組成的內容視圖）。超過門檻時，工作階段會先準備上下文壓縮，再繼續處理。下圖只呈現其中一條路徑，不代表每一回合都會產生摘要。

<!-- visual-id: pi-context-compaction -->
```mermaid
sequenceDiagram
    %% visual-id: pi-context-compaction
    accTitle: Pi 的自動上下文壓縮
    accDescr: AgentSession 檢查目前上下文是否超過設定門檻。若超過，上下文壓縮邏輯會從目前的上下文視圖選出較早的一段，請模型摘要，並回傳摘要和保留紀錄的邊界。AgentSession 將 CompactionEntry 附加到工作階段紀錄，根據摘要及保留的紀錄重建上下文視圖，再送出下一次請求。若未超過門檻，就略過這條上下文壓縮路徑。
    participant S as AgentSession
    participant C as 上下文壓縮邏輯
    participant H as 工作階段紀錄
    participant M as 模型
    alt 超過門檻
        S->>C: 根據目前上下文視圖準備
        C->>C: 選擇較早內容和近期邊界
        C->>M: 摘要較早的訊息
        M-->>C: 摘要
        C-->>S: 摘要 + firstKeptEntryId
        S->>H: 附加 CompactionEntry
        S->>H: 建立目前上下文視圖
        Note over S,H: 摘要 + 從保留邊界開始的紀錄
        S->>M: 送出下一次模型請求
    else 未超過門檻
        S->>M: 使用現有視圖送出請求
    end
```

讀圖時可以留意順序：Pi 先從目前的上下文選出內容、保存摘要和邊界，再建立下一次使用的視圖。工作階段紀錄和該視圖並不是同一件事。

## 切分點是從目前上下文視圖中選出

Pi 的 `prepareCompaction` 會根據工作階段路徑的 projection 處理，也就是組成目前對話視角的那些紀錄。它會從視圖尾端往前檢查，保留設定數量的近期上下文，再把較早的訊息和要保留的訊息分開。在 `v1.7.0` 中，預設近期上下文目標是 20,000 tokens；此值可以調整，也不保證最後請求會剛好使用這個數量。([Pi v1.7.0 `prepareCompaction`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/compaction/compaction.ts#L861-L901)；[切分點邏輯](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/compaction/compaction.ts#L791-L818)，檢查日期：2026-12-02。)

切分點也必須顧及訊息結構。例如，工具結果屬於產生該結果的工具呼叫。把兩者拆開，保留的上下文就會留下不完整的互動。Pi 的規則會處理這種情況；文件也說明，遇到太長、無法在邊界完整保留的使用者訊息時，有另外的處理方式。這份簡短導讀不涵蓋所有邊界狀況；重點是上下文壓縮並非單純「固定刪掉最舊的幾則訊息」。([Pi v1.7.0 compaction 邊界處理](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/compaction.md?plain=1#L100-L136)，檢查日期：2026-12-02。)

## 保存的項目會改變下一次請求看到的內容

摘要完成後，Pi 會把 `CompactionEntry` 附加到工作階段。這個項目包含摘要和 `firstKeptEntryId` 等欄位；後者指出摘要範圍之後第一筆保留紀錄的識別碼。Pi 後續建立上下文視圖時，會使用壓縮摘要，以及位於該邊界或之後的紀錄。較早的原始紀錄仍保存在工作階段檔案，但一般情況下不會全部重新放進目前的上下文視圖。([Pi v1.7.0 compaction 項目與視圖](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/session-format.md?plain=1#L224-L248)；[寫入與重建](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/agent-session.ts#L3345-L3350)；[項目欄位](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/compaction.md?plain=1#L140-L156)，檢查日期：2026-12-02。)

因此，保存的項目不只是一段短筆記。它把工作階段的兩部分接起來：代表較早上下文的摘要，以及從特定位置繼續的保留紀錄。多次上下文壓縮時，新的摘要可以沿用先前摘要，不必每次都從最初的工作階段重新開始。([Pi v1.7.0 多次 compaction](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/compaction/compaction.ts#L715-L731)，檢查日期：2026-12-02。)

Pi coding agent 的預設上下文壓縮也可能保存讀取或修改過的檔案等細節。這是 coding agent 特有的資訊，不是上下文壓縮的通用定義；理解主要流程不需要這部分。([Pi v1.7.0 檔案操作追蹤](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/compaction/compaction.ts#L1044-L1058)，檢查日期：2026-12-02。)

## 從 Pi 這個案例帶走什麼

可以重複使用的提問方式是：**系統保存了什麼？下一次會送出什麼？** Pi 用工作階段紀錄和 projection 後的上下文回答這兩個問題。它的門檻、切分規則、預留值和 `CompactionEntry` 格式，是該版本的實作選擇，不是所有 Agent 的必要條件。

上下文壓縮也無法保證摘要保留了未來工作所需的每項事實。Pi 的工作階段可能仍保存早期紀錄，但目前的模型請求不會自動收到所有紀錄。如果後續需要精確細節，應用程式必須讓它留在目前的視圖中，或從仍可使用的來源重新取回。

若想了解 Pi 如何把目前分支和 system prompt、上下文檔案、工具及 skills 組合起來，可以閱讀版本固定的 [Pi 工作階段與上下文說明](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/sessions.md?plain=1#L52-L62)。本篇只追蹤上下文壓縮路徑；分支摘要、擴充套件和 provider overflow recovery 是不同機制。

## 參考資料

- Pi，[Compaction 說明，v1.7.0](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/compaction.md)，檢查日期：2026-12-02。
- Pi，[`compaction.ts`，v1.7.0](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/compaction/compaction.ts)，檢查日期：2026-12-02。
- Pi，[`agent-session.ts`，v1.7.0](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/agent-session.ts)，檢查日期：2026-12-02。
- Pi，[工作階段與上下文，v1.7.0](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/sessions.md)，檢查日期：2026-12-02。
