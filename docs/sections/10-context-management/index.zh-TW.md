# 上下文管理

*Uncle Jack 的 Agent 筆記 · 更新於 2026-12-01 · 約 7 分鐘*

Agent 的對話變長，不代表它就會變得更可靠。應用程式仍要決定：下一次回覆時，模型應該收到哪些資訊？哪些舊資料可以先放下？

<!-- lesson-layer: plain -->

## 模型真的看得到之前發生的一切嗎？

想像 Northstar Books 求職助理已經花了幾輪查詢已儲存的職缺。現在我請它拿其中一個看起來合適的職缺和我的偏好比較，再草擬一段簡短的應徵說明。我也重申同一項限制：不要送出。

助理可能留有先前搜尋、提問和結果的紀錄。但下一次模型請求有有限的工作空間。應用程式為這次請求挑選的資訊，就是模型當下使用的**上下文**。其中可能包含我目前的要求、先前訊息、指示，以及工具回傳的結果。實際內容取決於應用程式和模型服務的設計。

這個差別很重要。已保存的對話和模型這次回覆會使用的資訊有關，但兩者不一定完全相同。有些服務會替應用程式保存對話狀態；應用程式仍要掌握 Agent 繼續工作時，哪些資訊能提供給模型。

## 讓有用的資訊容易被找到

就 Northstar 這項工作來說，目前的目標和「不要送出」這項限制必須保持清楚。已確認的偏好和相關職缺資料也很重要。大量無關的搜尋結果可能就不需要帶上。

<!-- visual-id: context-management-choices -->
| 如何處理較早的資訊 | Northstar 例子 | 可能出現的問題 |
|---|---|---|
| 保留 | 保留目前目標、不要送出的限制，以及這次比較需要的事實。 | 全部保留，可能讓已經無關的資訊擠占請求空間。 |
| 摘要 | 將查詢結果濃縮為「位於台北；經驗符合；未列出工時」。 | 摘要可能省略使用者之後會問到的細節。 |
| 省略 | 不帶入已經排除、而且與目前比較無關的職缺。 | 如果之後又需要這筆資料，助理可能得重新查詢；也可能已無法取得。 |

這是幾種選擇，不是每次都必須依序執行的三個步驟。如果我請助理比較找到的所有職缺，較早的查詢結果就不再無關。如果某項細節可能改變建議，就應保留明確事實，或再次確認。

真正有用的問題不是「還塞得下多少資料？」，而是「下一次回覆要正確回答目前的要求，需要哪些資訊？」任務改變時，答案也可能改變。

## 縮短紀錄，也可能遺失細節

對話變長時，應用程式可能會摘要或移除較早的內容，為接下來的工作留出空間。這種處理常稱為 **compaction（上下文壓縮）**。它可以縮小目前使用的上下文，同時保留任務的大方向，但摘要不是完整的對話副本。

這會帶來實際限制。「這份工作看起來合適」這種摘要，可能沒說明它為什麼合適，也可能漏掉「職缺沒有列出工時」。如果特定事實仍然重要，就應保留事實本身，而不只留下一個模糊結論。如果助理已經沒有原始資料，就應說明或重新查詢，而不是自行補上缺少的資訊。

上下文管理對長時間或資訊量大的任務有幫助。但它不能讓不準確的來源變準確，不能證明摘要保留了所有重要細節，也不會讓模型自動取得原本沒提供的資訊。

<!-- lesson-layer: advanced -->

## 工作階段紀錄與下一次請求是不同的視角

第 6 章中，應用程式把問題送給模型，收到工具請求、執行工具，再把結果交回模型。在較長的任務中，應用程式或 API 也可能跨回合保存對話項目。不過，每次要模型繼續回覆前，系統仍須遵守模型的 context window（上下文視窗）：也就是這次請求可使用的有限 token 空間。Token 是模型處理文字等輸入時使用的單位；實際計算方式依模型和服務而異。例如，OpenAI 說明 context window 會計入輸入、輸出和推理 tokens；Anthropic 則列出 system 指示、訊息、工具定義、工具結果和生成內容等項目。([OpenAI：Conversation State](https://developers.openai.com/api/docs/guides/conversation-state)；[Anthropic：Context Windows](https://platform.claude.com/docs/en/build-with-claude/context-windows)，檢查日期：2026-12-01。)

可以把問題分成兩個部分：

1. **系統保留了哪些互動紀錄？** 有些 API 可以串接或保存對話項目；其他應用程式也可能自行管理紀錄。
2. **下一次模型請求會使用什麼？** 內容必須符合模型限制，並且和目前的回覆有關。

這是彼此相關、但不相同的設計問題。並非每個 Agent 都會保存完整逐字稿，或在每次請求時重播所有內容。OpenAI 文件列出幾種對話狀態做法，包括手動提供歷史訊息、串接回應，以及使用 Conversations 物件。這些是特定產品承載狀態的方式，不是所有 Agent 都必須採用的架構。([OpenAI：Conversation State](https://developers.openai.com/api/docs/guides/conversation-state)，檢查日期：2026-12-01。)

## 上下文壓縮是用細節換取空間

其中一種做法是用摘要取代部分較早的訊息，同時保留較新的內容。OpenAI 和 Anthropic 都有文件說明由服務端管理的上下文壓縮，但 API 和輸出格式不同。上下文壓縮是各家服務提供的功能，不是每個 Agent 都必須採用的做法。([OpenAI：Compaction](https://developers.openai.com/api/docs/guides/compaction)；[Anthropic：Compaction at a token threshold](https://platform.claude.com/docs/en/build-with-claude/compaction-threshold)，檢查日期：2026-12-01。)

不論是哪一種 API，設計上的取捨都相似：縮減較早的上下文，可以替下一階段騰出空間，但摘要可能漏掉原本的措辭、證據或不確定性。Harness 應讓任務關鍵資訊保持清楚，不要把尚未確認的觀察改寫成確定事實；如果精確資訊很重要，就應保留來源或重新查證。該採用什麼規則取決於任務；「全部保留」和「全部摘要」都不是安全的通用規則。

本章例子是用來說明設計選擇，並不是即時模型執行結果。Anthropic 將 context engineering 描述為替 Agent 選擇有限上下文中要放入的資訊，也介紹了長時間工作中的 compaction 等方法。這是實務建議，不能證明某種配置會改善每個模型或任務的表現。([Anthropic：Effective context engineering for AI agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents)，發布於 2025-09-29；檢查日期：2026-12-01。)

## 上下文管理不等於長期記憶

本章討論的是：持續進行同一項工作時，下一次回覆要提供哪些資訊。下一章會處理另一個問題：Agent 應保留哪些資訊，供稍後的任務或工作階段取回？摘要可以幫助目前的工作繼續進行，但不代表它就是可靠的長期記憶。

先記住這個差別：**對話可以很長，但每次模型請求仍需要一個有限而有用的對話視角。**

## 參考資料

- OpenAI，[Conversation State](https://developers.openai.com/api/docs/guides/conversation-state)，檢查日期：2026-12-01。
- OpenAI，[Compaction](https://developers.openai.com/api/docs/guides/compaction)，檢查日期：2026-12-01。
- Anthropic，[Context Windows](https://platform.claude.com/docs/en/build-with-claude/context-windows)，檢查日期：2026-12-01。
- Anthropic，[Compaction at a token threshold](https://platform.claude.com/docs/en/build-with-claude/compaction-threshold)，檢查日期：2026-12-01。
- Anthropic，[Effective context engineering for AI agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents)，發布於 2025-09-29；檢查日期：2026-12-01。
