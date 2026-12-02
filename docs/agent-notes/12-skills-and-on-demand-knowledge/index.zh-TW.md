# Skills 與按需載入的知識

*Uncle Jack 的 Agent 筆記 · 更新於 2026-12-01 · 約 7 分鐘*

不必每次提出要求，都重新貼上相同的指示。Skill 可以保存一套可重複使用的程序，讓 Agent 在遇到相關任務時取用，其他不相關的工作則不必載入這些細節。

<!-- lesson-layer: plain -->

## 一份檢查清單，適用於多個職缺

我們回到 Northstar Books 求職助理。我請它比較一份已保存的職缺和我的偏好。比較時應該遵循熟悉的步驟：檢查我偏好的地點和工時、比較職缺要求的經驗與刊登內容，並標出職缺沒有說明的資訊。

我可以在每次要求時都貼上這份檢查清單。但如果請 Northstar 比較 10 個職缺，我就得一直重複。也可能有一兩次忘記其中一個步驟。比較方便的做法，是把這套程序放在某個地方，讓助理在我要求比較職缺時可以取用。

這種可重複使用的程序就是 **skill**。Skill 將某類任務的指示打包在一起，也可以附上參考資料等輔助內容。重點不在某個特殊檔名，而是讓程序在相關時可供取用，同時不必讓每次對話都帶著全部細節。

### 保存的偏好不是程序

第 11 章用 memory 保存關於我的資訊，例如我偏好白天工作。Skill 回答的是另一個問題：Northstar 拿到職缺後，應該如何把職缺和使用者提供的偏好做比較？

Skill 和工具也不一樣。求職工具可能負責搜尋職缺；Skill 可以告訴 Northstar 拿到職缺後要檢查什麼。工具負責執行操作；Skill 則使用應用程式原本提供的操作來引導一套程序。

如果 Northstar 沒有搜尋職缺的方法，Skill 不會憑空替它建立搜尋功能。如果應用程式不允許它送出履歷，新增 Skill 也不會賦予這項權限。Skill 可以引導工作，但 Agent 能做什麼，仍由周邊的應用程式決定。

## 任務需要時，再載入相關步驟

[Agent Skills 格式](https://agentskills.io/home)描述了 **progressive disclosure（漸進式揭露）**：依序載入內容的方式。相容的用戶端可以先提供簡短的名稱和說明。當 Agent 判斷任務似乎符合時，再讀取完整程序；如果還需要某項細節，也可以再讀取獨立存放的參考資料。

以下是 Northstar 的一種示意流程。這是 Agent Skills 相容用戶端支援的模式，不代表每種產品都會用相同方式觸發或載入 Skill。

<!-- visual-id: skill-on-demand-loading -->
```mermaid
sequenceDiagram
    %% visual-id: skill-on-demand-loading
    accTitle: 只有符合任務時才載入求職比較 skill
    accDescr: 在一種示意性的 Skill 相容用戶端中，使用者請助理比較已保存的職缺。用戶端提供可用 Skill 的說明，由 Agent 判斷求職比較 Skill 是否符合。如果符合，Agent 會讀取主要程序，也可能再讀取獨立的比較條件參考資料，接著回傳比較結果。如果任務不符合，Agent 就不載入這個 Skill。實際觸發與載入方式會因用戶端而異。
    actor User as 使用者
    participant Client as Skill 相容用戶端
    participant Agent
    participant Folder as Skill 資料夾
    User->>Client: 請比較一份已保存的職缺
    Client->>Agent: 任務及可用 Skill 的說明
    alt Agent 判斷符合
        Agent->>Folder: 讀取 SKILL.md
        Folder-->>Agent: 比較程序
        opt 需要詳細欄位定義
            Agent->>Folder: 讀取 comparison-criteria.md
            Folder-->>Agent: 欄位定義
        end
        Agent->>Client: 回傳比較結果
        Client-->>User: 顯示結果
    else 沒有符合的 Skill
        Agent->>Client: 不使用這個 Skill 回覆
        Client-->>User: 顯示回覆
    end
```

有用之處在於：不必每個問題都載入詳細清單。詢問書店營業時間時，不需要 Northstar 的求職比較程序；要求比較職缺時，才可能用得上。

這種方式也有極限：「需要時可用」不代表「一定會選對」。如果 Skill 的說明含糊，Agent 可能沒找到它，或把它用在錯誤的任務上。即使程序寫得很清楚，也不能讓錯誤的職缺內容變正確。Agent 仍要分清楚哪些是刊登明確提供的事實，哪些資訊仍然未知。

<!-- lesson-layer: advanced -->

## Skill 資料夾裡有什麼？

開放的 [Agent Skills 規格](https://agentskills.io/specification)將 Skill 定義為一個至少包含 `SKILL.md` 的資料夾。這個檔案有簡短的 `name` 和 `description`，接著放入操作指示。資料夾也可以選擇加入參考資料、腳本或其他資源。規格提供一種共同的打包形式，但不會讓每個用戶端的行為都變得相同。

Northstar 的小型範例有一個 `SKILL.md`，描述何時該比較職缺，以及比較步驟。另一個 `comparison-criteria.md` 則列出要檢查的欄位。主檔會指向參考資料，讓額外細節只在比較需要時才載入。你可以查看[範例 Skill 指示](example/compare-job-listing/SKILL.md)、[比較條件](example/compare-job-listing/references/comparison-criteria.md)，以及[這個範例能說明與不能證明的部分](example/README.md)。

網頁版會從操作指示開始顯示。開啟 [SKILL.md 原始檔](https://github.com/hey-unclejack/agent101/blob/main/docs/agent-notes/12-skills-and-on-demand-knowledge/example/compare-job-listing/SKILL.md)，就能看到檔案開頭的 `name` 和 `description`。

這個資料夾使用白話指示：只採用使用者確實提供的偏好、把未知資訊標示為未知，不要猜測。它展示的是檔案格式和一套建議程序，並不是實際執行 Skill 的 Agent 示範。

## 共用格式不代表用戶端行為相同

這項標準說明資料夾的格式，以及逐步揭露內容的方式。至於如何找到 Skill、是否可以直接呼叫、支援哪些額外欄位、能否執行附帶腳本，則由產品決定。例如，OpenAI 文件記載 ChatGPT 和 Codex 支援直接呼叫和自動選取；Claude Code 文件則說明它自己的呼叫控制和對共用格式所做的延伸。([OpenAI，〈Build skills〉](https://developers.openai.com/codex/skills/)；[Claude Code，〈Skills〉](https://code.claude.com/docs/en/skills)，檢查日期：2026-12-01。)

<!-- visual-id: skill-format-vs-client -->
| 共用的 Skill 資料夾可以提供 | 用戶端或應用程式仍要決定 |
|---|---|
| 協助辨認任務的名稱和說明 | 從哪裡搜尋 Skill，以及如何選取 |
| 可重複使用的程序指示 | 如何把指示加入模型上下文 |
| 選擇性參考資料、素材或腳本 | 哪些工具可用，以及是否允許執行附帶程式碼 |

因此，「格式可攜」不等於「到哪裡都完全一樣」。即使 Skill 資料夾符合規格，在特定用戶端上也可能需要調整。把腳本放進 Skill，也不會自動授權 Agent 執行。這些決定屬於承載 Agent 的執行環境。

## 從真正重複發生的問題開始

把每個偏好或指示都變成一個檔案，很容易讓人覺得很完整。但我會先找出助理在哪一類重複任務中，步驟不清楚或前後不一致。接著只寫下解決這個問題所需的程序；如果細節並非每次都需要，就移到參考檔；最後用幾個有代表性的要求試試看。

Anthropic 的 Skill 建立指南也建議先從實際任務缺口開始，再用有代表性的案例反覆調整。這是作者的實務建議，並不保證每個模型或任務都會因 Skill 而改善。([Anthropic，〈Equipping agents for the real world with Agent Skills〉，發布於 2025-10-16；檢查日期：2026-12-01](https://www.anthropic.com/research/equipping-agents-for-the-real-world-with-agent-skills)。)

我會記住這個簡單差別：**memory 帶著挑選過的資訊往後走；skill 帶著可重複使用的程序；tool 執行某個操作。**至於怎麼提供這些內容，以及 Agent 可以做哪些事，則由應用程式決定。

## 參考資料

- Agent Skills，[概覽](https://agentskills.io/home)與[規格](https://agentskills.io/specification)，檢查日期：2026-12-01。
- OpenAI，[Build skills](https://developers.openai.com/codex/skills/)，檢查日期：2026-12-01。
- Anthropic，[Claude Code Skills](https://code.claude.com/docs/en/skills)，檢查日期：2026-12-01。
- Anthropic，[〈Equipping agents for the real world with Agent Skills〉](https://www.anthropic.com/research/equipping-agents-for-the-real-world-with-agent-skills)，發布於 2025-10-16；檢查日期：2026-12-01。
