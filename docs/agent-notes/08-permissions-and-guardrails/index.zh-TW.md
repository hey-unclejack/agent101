# Permissions and Guardrails

*Uncle Jack 的 Agent 筆記 · 更新於 2026-12-01 · 閱讀約 7 分鐘*

Agent（代理）能找出職缺，那它能不能不先問我，就直接替我送出履歷？我會在
執行程式之前劃清界線：有些要求可以直接處理，有些要先得到本人確認，
有些則超出助理獲得的權限。

<!-- lesson-layer: plain -->

## 同一個助理，三種不同要求

我們繼續使用 Northstar Books 求職助理。它有一份使用者存下來的職缺清單。
查看清單是影響較小、容易停止的動作；送出履歷代表使用者向雇主提出申請；
如果使用者只要求搜尋，助理卻自行寄信給雇主，那就超出這次任務的範圍。

我會讓這些要求得到不同結果：

<!-- visual-id: permission-outcomes -->

| 要求 | 範例政策結果 | 原因 |
|---|---|---|
| 搜尋 Northstar Books 的已儲存職缺 | 允許 | 只讀取助理已存下的資料。 |
| 替指定職缺送出履歷 | 先詢問 | 助理會代表使用者送出內容。 |
| 使用者沒要求，卻寄信給雇主 | 拒絕 | 應用程式有這項操作，但使用者沒有授權助理使用它。 |

這只是其中一種政策設計，不是所有 Agent 都得照用的固定清單。真正該問的是：
**這個助理實際獲得了哪些權限？**「最小權限」原則是只授予系統完成指定工作
所需的存取權限。這是通用的安全原則，不是專為 Agent 設計的標準流程。
（[NIST SP 800-53 Rev. 5，AC-6](https://csrc.nist.gov/CSRC/media/Projects/risk-management/800-53%20Downloads/800-53r5/SP_800-53_v5_1-derived-OSCAL.pdf#page=39)。）

## 動手之前先檢查

Model 可以提出工具要求，但要求本身不代表已獲授權。應用程式必須先檢查這個
動作，再呼叫真正執行工作的函式。即使寄信 handler 已存在，也能在工具清單中
提供，政策仍可以拒絕授權這項操作。如果結果是「拒絕」，函式就不會執行；如果
結果是「先詢問」，應用程式會針對這個具體動作暫停詢問。使用者回答「不」時，
函式同樣不會執行。

```mermaid
flowchart TD
    %% visual-id: permission-gate
    accTitle: 工具執行前的權限檢查
    accDescr: 工具要求先交給政策判斷。如果政策不允許這個動作，要求就會被拒絕並停止。如果政策允許，應用程式接著檢查是否需要確認。不需確認的動作會交給 handler 執行；需要確認時，應用程式會針對該要求詢問使用者，獲得同意才執行，否則停止。
    A[收到工具要求] --> B{政策允許這個動作嗎？}
    B -- 否 --> X[停止：拒絕要求]
    B -- 是 --> C{需要使用者確認嗎？}
    C -- 否 --> H[執行工具 handler]
    C -- 是 --> D[詢問這個動作]
    D --> E{使用者同意了嗎？}
    E -- 否 --> Y[停止：不執行 handler]
    E -- 是 --> H
```

從上往下讀：只有政策允許時才會走到 handler；需要確認的路徑還必須先得到
使用者同意。工具清單可以限制 Model 能提出哪些要求，但應用程式仍要在實際
執行動作的地方檢查權限。現行 Agent 安全指引也列出了工具濫用和權限過大的
風險。（[OWASP Top 10 for Agentic Applications 2026：ASI02、ASI03](https://genai.owasp.org/top-10-for-agentic-applications-2026/)。）

這種簡單的確認提示不等於完整的審核系統。真實應用程式需要讓使用者看清楚
究竟會送出什麼，而且同意必須對應到那一個具體動作。第 13 章會深入介紹完整的
人工審核流程。現在先記住這條界線：**先檢查；政策允許後才執行動作。**

<!-- lesson-layer: advanced -->

## 在 dispatch 邊界檢查政策

這個程式範例不需要 Model、帳號或網路連線，就能看見三種結果。它使用本機的
虛構職缺資料，以及一個模擬送出履歷的 handler。這個 handler 只會把紀錄存在
記憶體中，不會聯絡任何雇主。

第一段先列出政策和實際執行工作的函式。這裡的政策只是應用程式自己維護的
對照表：允許搜尋，送出履歷則需要確認。**handler** 是負責執行某項具名工作的
函式。

```python
--8<-- "agent-notes/08-permissions-and-guardrails/example/permissions.py:policy-and-handlers"
```

接著，讓政策沒有列出的動作一律被拒絕。注意：範例中雖然有 `email_employer`
handler，政策卻沒有授權它。因此，應用程式有這項操作，不代表助理已獲准使用。
如果政策值本身無效，程式也會停止要求，不會把錯誤設定當成授權。

```python
--8<-- "agent-notes/08-permissions-and-guardrails/example/permissions.py:permission-check"
```

Dispatcher 會先檢查結果，再查找並呼叫 handler。若要求需要確認，程式會顯示
雇主名稱和職缺名稱，只有回答 `yes` 才繼續。使用者拒絕或提出未知要求時，程式
會在執行前返回。

```python
--8<-- "agent-notes/08-permissions-and-guardrails/example/permissions.py:confirmation-and-dispatch"
```

小型示範會先搜尋，再詢問是否送出一份虛構履歷，最後嘗試寄信給雇主。寄信
handler 確實存在，但政策沒有授權這項操作。你可以在本機執行，並在提示時輸入
`yes` 或 `no`，觀察確認與拒絕的不同結果。

```python
--8<-- "agent-notes/08-permissions-and-guardrails/example/permissions.py:demo"
```

以下是由同一份原始碼組合而成的完整程式：

```python
--8<-- "agent-notes/08-permissions-and-guardrails/example/permissions.py:complete-program"
```

原始碼中的 `--8<--` 註解只是標記本文引用的片段，Python 會忽略它們。
[範例 README](example/README.md) 列有執行方式、預期行為和自動檢查。

這個範例能證明的事情有限：它能驗證本機程式的 dispatch 路徑，但沒有連接
Model 或雇主，也不會驗證真人身分、實際履歷內容，或保護正式環境。三種結果
是為了教學選用的設計；主控台提示也只是極簡的確認示範。shareAI-lab 的權限
章節讓我注意到一個有用的教學順序：在既有工具 handler 前插入權限檢查；不過，
它的 README 也說明，字串比對 deny-list 只是示範，不能當成完整的安全邊界。
（[shareAI-lab，`s03_permission/README.zh.md`](https://github.com/shareAI-lab/learn-claude-code/blob/main/s03_permission/README.zh.md)、
[`code.py`](https://github.com/shareAI-lab/learn-claude-code/blob/main/s03_permission/code.py)，
查閱日期：2026-12-01。）

可以重複使用的核心想法，比任何一種政策設計都精簡：**工具要求只是提議；
必須先由可信任的應用程式程式碼檢查，才可以執行。**

## 參考資料

- NIST，[SP 800-53 Rev. 5，AC-6 Least Privilege](https://csrc.nist.gov/CSRC/media/Projects/risk-management/800-53%20Downloads/800-53r5/SP_800-53_v5_1-derived-OSCAL.pdf#page=39)。
- OWASP，[Top 10 for Agentic Applications 2026](https://genai.owasp.org/top-10-for-agentic-applications-2026/)，包含 [ASI02 Tool Misuse](https://genai.owasp.org/agentic-applications-2026/asi02-tool-misuse-and-exploitation/) 和 [ASI03 Identity and Privilege Abuse](https://genai.owasp.org/agentic-applications-2026/asi03-identity-and-privilege-abuse/)。
- OpenAI，[Guardrails and human review](https://developers.openai.com/api/docs/guides/agents/guardrails-approvals)，查閱日期：2026-12-01。
- shareAI-lab，[`s03_permission/README.zh.md`](https://github.com/shareAI-lab/learn-claude-code/blob/main/s03_permission/README.zh.md) 和[範例程式](https://github.com/shareAI-lab/learn-claude-code/blob/main/s03_permission/code.py)，查閱日期：2026-12-01。
