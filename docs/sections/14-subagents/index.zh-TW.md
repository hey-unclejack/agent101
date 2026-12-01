# Subagents

*Uncle Jack 的 Agent 筆記 · 更新日期：2026-12-02 · 約 7 分鐘*

**多加幾個 Agent 幫忙，不代表主要負責的 Agent 就可以少負點責任。**
Subagent 可以處理大任務中的一小部分，但 parent Agent 仍要決定委派什麼，
也要判斷收到的結果是否能用。

<!-- lesson-layer: plain -->

## 交辦一件有用的小任務

Northstar Books 正協助我準備一份求職申請。職缺說明很長。Northstar 可以在
一次執行中讀完內容、比對我的經歷，再撰寫申請文件；也可以請一個專門的
Agent 先摘出職缺明確列出的要求，再用這份短結果準備草稿。

第二個 Agent 就是 **Subagent（子 Agent）**：受另一個 Agent 委派、負責完成較大任務中
一部分工作的 Agent。第一個 Agent 是 **parent**。它把任務交給 child，之後
再接收 child 的工作成果。Northstar 可以這樣交辦：「閱讀這份職缺說明，
只列出雇主明確寫出的要求。每項都附上原文依據；不清楚的地方標示為未知。」

這項交辦說明了範圍和交付內容，也提供 child 完成工作的必要資訊，同時把
整份申請留在 Northstar 手上。Subagent 可以專心讀職缺說明；Northstar 仍
需要對照原文，確認摘錄是否正確。Subagent 的回答是另一個 Agent 產生的
結果，不是獨立證據。

Parent 不應假設 child 看得到原始對話中的所有內容。有些系統會給 child 獨立
的上下文；有些會傳遞 parent 歷史的一部分，或以其他方式共享狀態。交辦內容應
該包含 child 真正需要的來源、相關事實和限制。如果 Northstar 要的是雇主寫出的
資訊，而不是根據我的偏好猜測，「只能使用已儲存的職缺說明」就是有用的界線。

```mermaid
flowchart TD
    %% visual-id: subagent-delegation-return
    accTitle: Parent Agent 委派並檢查子任務
    accDescr: Parent 定義明確的子任務，並把相關背景交給 child Agent。Child 完成工作後把結果交回 parent。Parent 檢查結果，再將有依據的發現用在較大的任務中。
    A[Parent 定義明確的子任務] --> B[傳入任務和相關背景]
    B --> C[Child Agent 完成子任務]
    C --> D[把結果交回 parent]
    D --> E[Parent 檢查結果]
    E --> F[在較大的任務中使用有依據的發現]
```

圖從 parent 流向 child，再回到 parent。在這個例子裡，child 不會提交申請，
也不會替我決定應該聲稱什麼。Northstar 會核對收到的筆記與職缺內容，將它們
和我確實提供過的資料合併，再負責草稿。

## 什麼時候第二個 Agent 有幫助？

當大任務裡有一件工作範圍清楚，而且成果能交回來使用時，Subagent 可能有用。
例如，一個 worker 可以摘錄職缺要求，Northstar 同時整理我先前提供的經歷。
如果兩件事不需要彼此的結果，系統可以讓它們同時進行；最後仍需要 parent
合併兩邊的發現。

多一個 Agent 不一定讓結果更好。委派會增加一次模型任務，可能花更多時間、
使用更多 token，還會多出一份需要檢查的結果。兩個 child 可能做重複工作，
或回傳彼此不一致的發現。Child 也可能缺少 parent 以為不必說明的背景。如果
任務很小、步驟固定，或依賴難以摘要的細節，讓一個 Agent 做完可能更簡單。

Subagent 和一般工具也有差別。工具通常執行一項定義好的操作，例如查詢已儲存的
職缺。Subagent 則是另一項由模型主導的任務：它可以解讀交辦內容，也可能使用
自己可用的工具來完成工作。系統仍然要決定 child 會拿到哪些指示和能力。給 child
更多能力，不會自動讓它更適合這項工作。

只有彼此獨立的工作才適合同時進行。如果 Northstar 必須先知道是哪家公司招聘，
才能搜尋該公司的申請表格，後一項工作就依賴前一項結果。它應該等第一項工作完成，
或由 parent 明確安排先後順序。否則 child 可能根據猜測搜尋，或重複做同一件事。

有用的問題不是「我能不能再加一個 Agent？」而是「我能否清楚描述其中一項
工作、提供它需要的資訊，並妥善使用它交回來的結果？」

<!-- lesson-layer: advanced -->

## 專家 Agent 有兩種參與方式

不同實作對專家完成工作的處理方式不一樣。在 OpenAI Agents SDK 中，一種模式
把專家 Agent 當成工具：manager 呼叫它處理明確的子任務，收到結果後繼續控制
對話。另一種模式叫做 **handoff**，會把目前的對話交給專家，讓它直接回覆
使用者。這是該 SDK 對兩種控制方式的命名，不是所有 Agent 系統都必須遵守的
規則。([OpenAI Agents SDK，〈Agent orchestration〉，查閱日期：2026-12-02](https://openai.github.io/openai-agents-python/multi_agent/)。)

在 Northstar 摘錄職缺要求的任務中，manager 應該保留控制權：摘錄清單只是
撰寫申請的一項輸入，不是最終答覆。如果專家接手後需要直接與使用者互動，
handoff 可能比較合適。Parent 和 child 的關係本身，並不決定實作要採用哪種
互動方式。

這個差別會影響要委派什麼。如果 parent 需要比較多個結果，就應該先保留控制權，
完成整合。如果下一位專家應該接手並直接回覆使用者，而且前一個 Agent 不必再合併
其他工作，轉移對話可能更簡單。不同 framework 可能提供其中一種或兩種模式；專家
Agent 收到的狀態也會依設定而不同。

Anthropic 將一種架構稱為 **orchestrator-workers**：中央模型把任務拆成子任務、
交辦出去，再整合結果。這能用來理解 Northstar 的例子，但它是描述一種常見
模式的技術文章，不是正式標準。([Anthropic，〈Building effective AI agents〉，
查閱日期：2026-12-02](https://www.anthropic.com/research/building-effective-agents)。)

我會用這句話提醒自己如何設計委派：**說清楚 child 要交付什麼、提供它需要的
背景和限制，並讓 parent 負責檢查結果如何被使用。** Subagent 能分擔工作，
卻不能免除理解整個任務的責任。

## 參考資料

- Anthropic，[Building effective AI agents](https://www.anthropic.com/research/building-effective-agents)，「Workflow: Orchestrator-workers」；查閱日期：2026-12-02。
- OpenAI Agents SDK，[Agent orchestration](https://openai.github.io/openai-agents-python/multi_agent/)；查閱日期：2026-12-02。
