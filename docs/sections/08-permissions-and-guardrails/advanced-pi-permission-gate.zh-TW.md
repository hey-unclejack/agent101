# 08.（選讀）Pi 的權限閘門及其限制

*Uncle Jack 的 Agent 筆記 · 資料檢查日期：2026-12-01 · Pi commit `e44181f237a1fbe641ce71055a79ff214530aba4` · 閱讀時間約 5–7 分鐘*

Agent（代理）有工具，代表每次動作前都會詢問嗎？Pi 提供了一個很好的答案：**不會，預設不是如此。** Pi 的一個範例擴充功能會檢查特定的 Bash 請求，但這和每次呼叫工具前都內建詢問不同，也和限制程式能接觸電腦哪些資源的隔離機制不同。

<!-- lesson-layer: plain -->

## 三種聽起來相似的控制

我以前以為「Agent 有權限控制」代表有一個開關，能決定它可以做什麼。看了 Pi 的實作後，我比較容易把這幾層分開理解。

第一，應用程式會決定提供哪些工具。如果助理沒有寄信工具，就不能透過這個應用程式要求寄信。這限制了可要求的動作，但不會逐次判斷某個已提供的工具能不能執行。

第二，應用程式可以在某個請求執行前先檢查它。Pi 的選用 `permission-gate` 擴充功能會檢查特定的 Bash 命令字串，視情況詢問使用者或擋下請求。這個檢查掛在請求處理路徑上；它不是 Pi 每次呼叫任何工具前都會顯示的通用確認視窗。

第三，作業系統或容器可以限制執行中的程式能接觸哪些資源。如果前面的檢查沒有涵蓋、漏看或判斷錯誤，這一層就很重要。只告訴 Agent 在某個資料夾工作，本身不會阻止程式讀取或修改其他檔案。

Pi 的安全文件指出，coding agent 會使用啟動它的帳號權限，而且不會在每次工具呼叫前詢問。文件也提醒，除非有另外的邊界加以限制，擴充功能和子程序也會共用這些權限。這些說法描述的是所引用版本的 Pi，不代表所有 Agent 框架都如此。[Pi 安全文件](https://github.com/earendil-works/pi/blob/e44181f237a1fbe641ce71055a79ff214530aba4/packages/coding-agent/docs/security.md)

因此，值得問的不只是「它有沒有權限閘門？」還要問：閘門看得到什麼、會檢查哪些動作，以及閘門失效時由什麼限制程式的活動範圍。這個擴充功能是一個檢查點，但不是包住整台電腦的安全牆。

<!-- lesson-layer: advanced -->

## Pi 的範例實際檢查什麼

以下說明 Pi 官方的範例擴充功能，來源固定在 commit `e44181f237a1fbe641ce71055a79ff214530aba4`，並於 2026-12-01 檢查。這是需要自行啟用的範例，不是 Pi 內建、每次呼叫工具前都會出現的確認視窗。

擴充功能會監聽 `tool_call` 事件，在工具執行前檢查請求。如果工具不是 `bash`，它就略過。對 Bash 請求，它會讀取命令內容，再比對少數模式，例如涉及 `sudo` 或大範圍變更檔案權限的命令。[來源：`permission-gate.ts` 第 13–17 行](https://github.com/earendil-works/pi/blob/e44181f237a1fbe641ce71055a79ff214530aba4/packages/coding-agent/examples/extensions/permission-gate.ts#L13-L17)

如果命中某個模式，而且目前有互動介面，擴充功能會詢問使用者。如果沒有互動介面，它預設會擋下請求；使用者沒有選擇「Yes」也會被擋下。只有明確選擇同意，才會讓一般工具處理流程繼續。[來源：`permission-gate.ts` 第 19–32 行](https://github.com/earendil-works/pi/blob/e44181f237a1fbe641ce71055a79ff214530aba4/packages/coding-agent/examples/extensions/permission-gate.ts#L19-L32)

最後這一步很容易被過度解讀。「擴充功能沒有擋下這個請求」不等於「這個命令很安全」。範例只檢查 Bash，而且只檢查符合少數指定模式的字串。其他命令、其他工具，或模式沒有涵蓋的情況，都可能走不同路徑。這個範例展示的是請求可以在哪裡被檢查，並沒有證明檢查已經完整。

它也沒有建立獨立的安全邊界。Pi 的安全指南指出，工作資料夾不是存取邊界；專案信任設定控制的是是否載入專案資源，和限制工具存取是兩回事。若要真正限制 Pi 能接觸的檔案或其他資源，必須由執行環境提供，例如另外設定的作業系統帳號或容器。[Pi 安全文件，第 19–33 行](https://github.com/earendil-works/pi/blob/e44181f237a1fbe641ce71055a79ff214530aba4/packages/coding-agent/docs/security.md#L19-L33)

我會記住這個區別：**工具清單限制可以提出哪些請求；hook 可以檢查一項請求；執行環境的邊界則限制程式能接觸哪些資源。**它們處理的是相關問題，但彼此不能取代。完整的核准流程會在第 13 章「人在迴圈中」討論；部署隔離則留到課程後面的章節。

## 參考資料

- Pi，[Security](https://github.com/earendil-works/pi/blob/e44181f237a1fbe641ce71055a79ff214530aba4/packages/coding-agent/docs/security.md)，於 2026-12-01 檢查，commit `e44181f237a1fbe641ce71055a79ff214530aba4`。
- Pi，[Permission gate 擴充功能範例](https://github.com/earendil-works/pi/blob/e44181f237a1fbe641ce71055a79ff214530aba4/packages/coding-agent/examples/extensions/permission-gate.ts)，於 2026-12-01 檢查，同一 commit。
- Pi，[Extensions 文件](https://github.com/earendil-works/pi/blob/e44181f237a1fbe641ce71055a79ff214530aba4/packages/coding-agent/docs/extensions.md)，於 2026-12-01 檢查，同一 commit。
