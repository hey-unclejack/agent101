# 11.（選讀）Pi 的記憶擴充如何把記憶帶進上下文

*Uncle Jack 的 Agent 筆記 · 資料檢查日期：2026-12-01 · 約 7 分鐘*

存在硬碟裡的筆記，還不等於模型用得到的筆記。中間還需要一條路，讓它回到之後的請求中。

這篇拆解的是 `pi-memory` `v0.4.2`。它是列在 Pi 套件目錄中的第三方擴充，是一種實作案例；它不是 Pi 核心內建的記憶功能，也不是 Agent 記憶的通用定義。（[套件目錄](https://pi.dev/packages/pi-memory?name=pi-coding-agent)；[固定版本的 release](https://github.com/jayzeng/pi-memory/releases/tag/v0.4.2)。）

<!-- lesson-layer: plain -->

## 存下筆記和之後使用，是兩個步驟

第 11 章的 Northstar 會保存求職偏好，讓之後的職缺比較能用到。Pi 的 `pi-memory` 擴充把這個想法拆成兩部分：一部分負責保存筆記；另一部分負責在之後的模型請求中準備已保存的筆記。

用白話來看，流程是這樣：

1. 使用者請助理記住一項偏好。
2. 模型可以要求呼叫擴充提供的記憶寫入工具。
3. 擴充把筆記寫進硬碟上的 Markdown 檔案。
4. 之後的 Agent 回合開始前，擴充會整理一份有大小限制的記憶內容，加入 system prompt，也就是送給模型的指示與上下文。

模型不會憑空讀取檔案。擴充提供工具並負責檔案操作；回合開始前的步驟，才把已保存的文字帶進下一次請求。Pi 的擴充系統允許外掛程式註冊工具，也能參與 Agent 的生命週期。（[Pi `v1.7.0` 擴充指南](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/extensions.md)。）

這個擴充有一項取捨：預設流程會把一組有大小限制的基礎記憶放進 prompt；它不一定會針對當前問題重新搜尋唯一相關的筆記。擴充也提供另一種選擇性的搜尋路徑。這些是它的設計決定，不是所有記憶系統都必須採用的規則。

核心問題仍和主章相同：**哪些資訊要保存？哪些資訊應該提供給這次請求？** 接下來會沿著程式碼，看這個 Pi 擴充如何回答。

<!-- lesson-layer: advanced -->

## 首先，由模型要求寫入

擴充註冊了一個名為 `memory_write` 的工具。工具說明會告訴模型何時可以使用它，並提供兩個儲存位置：`long_term` 用來保存長期事實與偏好；`daily` 則用於只會附加內容的每日記錄。工具請求會帶上內容和目的地，真正執行寫入的是擴充的處理函式。（[`v0.4.2` 的 `index.ts` 工具定義](https://github.com/jayzeng/pi-memory/blob/v0.4.2/index.ts#L1634-L1656)。）

寫入長期記憶時，處理函式會在 `MEMORY.md` 附加文字或覆寫檔案，並加上時間戳記和 session 識別碼。每日記錄則寫入當天的檔案。寫入完成後，擴充會回傳工具結果，讓模型繼續對話。（[同一份固定版本原始碼中的寫入行為](https://github.com/jayzeng/pi-memory/blob/v0.4.2/index.ts#L1656-L1753)。）

這樣分工很重要：工具說明可以引導模型何時提出寫入要求，但真正讓資料留存的是擴充。因此，「模型說它會記住」還不能證明檔案已更新；工具結果才是這條路徑中可觀察到的證據。

## 接著，擴充組合下一次的 prompt

擴充的 `buildMemoryContext` 函式會讀取選定的檔案，組合成記憶區塊。在這個版本中，尚未完成的 scratchpad 項目和今天的記錄優先，其次是可選的搜尋結果、長期筆記和昨天的記錄。每個區塊都有個別限制，組合後也另有總量上限。（[`v0.4.2` 的上下文組合函式](https://github.com/jayzeng/pi-memory/blob/v0.4.2/index.ts#L780-L868)。）

Pi 的 `before_agent_start` hook 是接上下一次模型呼叫的地方。它取得組合好的記憶文字，回傳一份多了 Memory 區段的 system prompt。如果沒有記憶內容，就不會加上這個區段。（[`v0.4.2` 的回合開始前 hook](https://github.com/jayzeng/pi-memory/blob/v0.4.2/index.ts#L1539-L1584)。）

整條路徑就接起來了：

> 模型要求寫入記憶 → 擴充保存檔案 → 後續的 hook 整理出選定文字 → Pi 將更新後的 prompt 送給模型

第 11 章用 SQLite；這個擴充則使用 Markdown 檔。儲存方式不同，共通之處是把持久化資料交給之後的模型請求。

## 預設方式是有上限的快照，不是每次重新搜尋

在 `v0.4.2` 中，預設快照模式是 `stable`。擴充會在特定時機建立記憶快照，在更新前沿用相同的 prompt 文字。長期記憶寫入會標記快照，讓後續回合開始前更新；程式碼也會在新 session 等檢查點重新整理。原始碼註解說明，這項設計是為了讓本機模型的 prompt 前綴保持穩定。（[`v0.4.2` 的快照邏輯](https://github.com/jayzeng/pi-memory/blob/v0.4.2/index.ts#L1384-L1411)；[長期寫入時的更新標記](https://github.com/jayzeng/pi-memory/blob/v0.4.2/index.ts#L1698-L1717)。）

這種設計也有代價：預設加入 prompt 的是一組有上限、持續可見的記憶，不保證每項內容都和眼前的問題相關。如果使用 `per-turn` 模式且已安裝 qmd，擴充可以根據當前 prompt 搜尋並加入結果。在預設模式中，模型也可以在需要舊資料時主動要求呼叫 `memory_search`。qmd 和它的搜尋行為都是選擇性功能，不在這次拆解範圍內。（[`v0.4.2` 的模式與 hook 行為](https://github.com/jayzeng/pi-memory/blob/v0.4.2/index.ts#L1539-L1563)；[套件指南](https://github.com/jayzeng/pi-memory/tree/v0.4.2)。）

這是這個實作的核心取捨：**模型還不知道使用者要問什麼之前，應該先提供多少記憶？** 一組較廣的基礎記憶可能有助於使用常見偏好；每次重新搜尋則可能更精準，但會多出一個檢索步驟。兩種做法都不能保證筆記正確、最新或適合這次使用。

## 哪些想法可以帶到 Pi 以外

檔案配置、工具名稱、事件 hook、快照模式和字數上限，都是 `pi-memory` `v0.4.2` 的設計。其他 Agent 系統可能改用資料庫、搜尋服務，或不同的 prompt 組合方式。

可以帶走的問題比較簡單：**由什麼機制寫入記錄？之後由什麼機制挑選？又在哪個步驟把它放進模型請求？** 少了其中一步，持久化資料可能存在，卻幫不上下一次互動；放進太多內容，記憶也可能變成雜訊。主章提到的來源、時效、修正和刪除問題，仍然適用。

## 參考資料

- Pi，[`v1.7.0` 擴充指南](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/extensions.md)，檢查日期：2026-12-01。
- `pi-memory`，[`v0.4.2` 的 `index.ts`](https://github.com/jayzeng/pi-memory/blob/v0.4.2/index.ts)，檢查日期：2026-12-01。
- `pi-memory`，[`v0.4.2` release](https://github.com/jayzeng/pi-memory/releases/tag/v0.4.2)，發布日期：2026-08-11；檢查日期：2026-12-01。
- Pi，[`pi-memory` 套件目錄](https://pi.dev/packages/pi-memory?name=pi-coding-agent)，檢查日期：2026-12-01。
