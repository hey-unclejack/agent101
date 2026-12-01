# 12.（選讀）Pi 如何按需載入 Skills

*Uncle Jack 的 Agent 筆記 · 更新於 2026-12-02 · 約 6 分鐘*

Pi 不必在一開始就把每個 Skill 的完整指示都放進模型面前。它先提供一份簡短的 Skill 清單，再透過兩種路徑之一載入完整指示。這種分工很有用：Pi 可以準備檔案，但是否符合當前任務，仍由模型判斷。

<!-- lesson-layer: plain -->

## 找到 Skill，不等於使用 Skill

第 12 章裡，Northstar Books 有一個 `compare-job-listing` Skill：一套可重複使用的程序，用來把職缺刊登內容和使用者已提供的偏好做比較。想像同一個 Skill 現在也能讓 Pi 使用。

Pi 啟動時會在設定的位置尋找 Skills，並提供一筆簡短資料給模型：每個 Skill 的名稱、說明和檔案位置。此時 Pi 不會把完整程序放進對話。Pi 說明這樣做能讓詳細指示先留在模型的上下文之外，等需要時再載入。([Pi `v1.7.0` Skills 文件](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/skills.md)，檢查日期：2026-12-02。)

如果使用者請 Northstar 比較職缺，模型可以發現這個 Skill 的說明符合任務，並讀取程序。如果使用者問的是書店營業時間，這套程序可能無關，因此不會讀取。這裡的「可以」很重要：Pi 提供說明和讀取檔案的方法，但是否使用 Skill 是模型的選擇。Pi 的文件提醒，模型可能沒有載入其實相關的 Skill。

使用者也可以直接指定 Skill 名稱。這條路徑不需要等模型判斷說明是否符合任務。了解這個細節有助於理解 Pi，但 Agent Skills 格式並未要求所有用戶端都採用這種做法。

如果任務必須依照某份檢查清單處理，只靠自動選取可能不夠可靠。明確呼叫可以略過選取這一步，但模型仍可能誤解或漏掉指示。

要記住的差別很簡單：**Pi 可以確定地找到 Skill；但不能保證模型會選擇使用它。**

<!-- lesson-layer: advanced -->

## 追蹤 Pi `v1.7.0` 載入一個 Skill

我追查了 Pi `v1.7.0` release tag 的官方原始碼，檢查日期是 2026-12-02。一個 Skill 會經過用戶端的三個不同部分。它們負責的工作各不相同；不是單一「載入 Skill」步驟同時找到檔案並決定是否使用。

### 1. 資源載入器尋找檔案並讀取中繼資料

Pi 的 [`loadSkillsFromDir`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/skills.ts#L168-L286) 會在設定的資料夾中尋找 Skill 檔案。如果資料夾裡有 `SKILL.md`，Pi 就把該資料夾當作 Skill 根目錄；否則，它可以繼續搜尋子目錄。Pi 的 [`loadSkills`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/skills.ts#L414-L505) 會彙整適用位置和明確指定路徑中的 Skills。

Pi 接受檔案後，會解析 frontmatter（檔案開頭的中繼資料欄），並將名稱、說明和檔案路徑保留為 Skill 中繼資料。這一步仍只是「找到 Skill」。Pi 不會因為找到 `SKILL.md`，就立刻把它的內文放進提示。

### 2. 提示組建器提供一份簡短索引

Pi 的 [`formatSkillsForPrompt`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/skills.ts#L358-L386) 會將可見項目整理成 `<available_skills>` 區塊。每個項目包含名稱、說明和檔案位置，也會告訴模型可以用哪個既有的讀取工具載入符合任務的 Skill。

[`system-prompt.ts` 組建器](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/system-prompt.ts#L170-L182) 只會在 Pi 有可用的檔案讀取路徑時加入這個區塊。因此，這份簡短清單不只是顯示給使用者的列表，也是 Pi 隨任務一併提供給模型的資訊。

對 Northstar 來說，清單大意會是：「`compare-job-listing` 可以比較職缺；指示放在這個位置。」詳細條件則留在檔案中，直到模型或使用者要求 Pi 載入它們。

### 3. 自動選取和明確呼叫走不同路徑

在自動選取路徑中，模型會看到任務和簡短的 Skill 索引。如果它判斷某個 Skill 的說明符合任務，Pi 會引導它使用現有的讀取工具，例如 `read`，開啟 `SKILL.md`。檔案內容會回到模型的上下文。之後，如果指示要求讀取參考資料，模型也可以再讀取連結的參考檔。Pi 提供載入方式，但要不要讀取，是模型的判斷，不是載入器執行的固定規則。

在明確呼叫路徑中，使用者可以輸入 `/skill:compare-job-listing`，並附上要求。Pi 的 [`_expandSkillCommand`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/agent-session.ts#L2309-L2338) 會讀取 Skill 檔案、移除 frontmatter，再把 Skill 內容和使用者要求組合起來，之後才處理。這讓 Pi 的明確呼叫更可預期，但仍不能保證模型會遵循檔案中的每一項指示。

```mermaid
sequenceDiagram
    %% visual-id: pi-skill-loading-path
    accTitle: Pi 載入 Skill 的兩種方式
    accDescr: 在 Pi 的自動選取路徑中，Pi 將任務和簡短 Skill 清單提供給模型；模型可能判斷 Skill 符合任務，並使用既有讀取工具載入 SKILL.md，也可能不載入而繼續處理。在另一條明確呼叫路徑中，使用者指定 Skill 名稱，Pi 的 session handler 會先讀取檔案並將內容和要求組合，再交給模型。兩種路徑都是模型把回應傳回 Pi，再由 Pi 顯示給使用者；兩者都不保證模型會遵循所有指示。
    actor User as 使用者
    participant Pi
    participant Model as 模型
    participant File as SKILL.md
    alt 自動選取
        User->>Pi: 比較一份職缺
        Pi->>Model: 任務 + Skill 清單
        alt 模型判斷 Skill 符合
            Model->>Pi: read SKILL.md
            Pi->>File: 開啟檔案
            File-->>Pi: 指示
            Pi-->>Model: 傳回指示
            Model-->>Pi: 回應
        else 模型沒有選取此 Skill
            Model-->>Pi: 不載入 Skill，產生回應
        end
    else 明確呼叫
        User->>Pi: /skill:compare-job-listing + 要求
        Pi->>File: 讀取並展開呼叫
        File-->>Pi: 指示
        Pi->>Model: 指示 + 要求
        Model-->>Pi: 回應
    end
    Pi-->>User: 顯示回應
```

圖中要注意的是 **Pi 的檔案處理**與**模型選取**之間的界線。在自動路徑中，Pi 可以掃描檔案並準備 Skill 項目，但由模型決定是否讀取。在明確呼叫路徑中，則是使用者指定名稱後，由 session handler 載入。

Pi 也支援 `disable-model-invocation` 設定：它會讓 Skill 不出現在自動選取清單中，但仍能透過明確呼叫使用。這是 Pi 的實作細節，不是可攜的權限控制方式，也不是所有用戶端都必須遵循的欄位行為。詳情請見[固定版本的 Skill 文件](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/skills.md#understand-how-skills-load)。

## 這個案例說明什麼，又沒有說明什麼

Pi 讓第 12 章介紹的漸進式揭露概念變得具體：先提供簡短索引，再於任務需要時載入詳細指示。目錄搜尋、類似 XML 的提示區塊、`read` 工具提示和 slash command，都是 Pi 的選擇，並不代表其他 Agent Skills 用戶端都要照做。

而且，載入不等於遵循。Skill 可以告訴代理如何完成一項程序，但不能憑空建立缺少的工具，也不能保證模型會套用每個步驟。因此我會分開看待三件事：**Pi 找到了檔案；Skill 對模型可用；模型實際使用了 Skill。**在自動選取路徑中，前兩件事由用戶端處理；第三件事則涉及模型判斷。

## 參考資料

- Pi，[`v1.7.0` Skills 文件](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/skills.md)，檢查日期：2026-12-02。
- Pi，[`v1.7.0` 的 `skills.ts`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/skills.ts)，包含 `loadSkillsFromDir`、`loadSkills` 和 `formatSkillsForPrompt`；檢查日期：2026-12-02。
- Pi，[`v1.7.0` 的 `system-prompt.ts`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/system-prompt.ts)，Skill 區塊的組建；檢查日期：2026-12-02。
- Pi，[`v1.7.0` 的 `agent-session.ts`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/agent-session.ts)，`_expandSkillCommand`；檢查日期：2026-12-02。
