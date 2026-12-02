# Northstar 職缺比較 Skill

這是一個供閱讀的 Agent Skill 範例。你可以透過它看懂資料夾結構、啟用條件和操作步驟。

## 取得檔案

開啟 [GitHub 範例目錄](https://github.com/hey-unclejack/agent101/tree/main/docs/agent-notes/12-skills-and-on-demand-knowledge/example)，下載或查看原始檔。複製時請保留資料夾結構。

- [SKILL.md](compare-job-listing/SKILL.md) 包含何時該比較職缺，以及需要走哪些步驟。要看最上面的 `name` 和 `description`，請開啟 [原始檔](https://github.com/hey-unclejack/agent101/blob/main/docs/agent-notes/12-skills-and-on-demand-knowledge/example/compare-job-listing/SKILL.md)。
- [比較條件](compare-job-listing/references/comparison-criteria.md) 列出比較時可查閱的欄位。

## 怎麼閱讀這份範例

先讀 `SKILL.md` 的名稱和描述，看看什麼樣的請求會用到它。再讀操作步驟，找到它何時需要載入比較條件。Northstar 必須先拿到職缺和求職者說過的偏好，才有資料可比。

本課沒有提供可啟動這個 Skill 的用戶端或執行指令。這些檔案不會讀取私人記憶、授權工具、呼叫模型或送出申請。不同用戶端可能採用不同的探索及載入方式。
