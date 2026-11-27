# LLM 與 Agent

*Uncle Jack 的 Agent 筆記 · 更新於 2026-11-27 · 約 7 分鐘*

<!-- lesson-layer: plain -->

## 先說答案

LLM 產生輸出，Agent 把工作往前推進。

這是我筆記裡最短的版本。它很有用，但稍微整齊過頭，所以更精確的說法是：

> LLM 是一個把收到的上下文轉成輸出的模型。Agent 則是一個有明確界線的軟體系統，
> 會利用模型、可用行動與觀察到的結果，朝目標前進。

LLM 可以理解要求、草擬答案，也可以提出下一個行動。不過，光是它的答案說自己讀過
私有程式碼庫、執行過命令或修改過檔案，不代表那些事情真的發生了。這些動作都需要
外圍系統提供存取權、執行能力、狀態與規則。

Google 目前的入門說明從最底層來看語言模型：它會根據上下文，估算 token 或 token
序列出現的機率。現代 LLM 可以產生非常豐富的輸出，但模型本身的運算，和包在模型
外面的產品，仍然不是同一個東西。
[要理解兩者的差異，可以先從模型本身的定義開始。](https://developers.google.com/machine-learning/crash-course/llm)

## 同一個要求，兩種完全不同的情況

假設我寫下：

> 找出這個測試失敗的原因，然後修好它。

如果我只把錯誤訊息交給 LLM，它可能說明最有可能的原因，還能寫出一個看起來合理的
patch。這已經很有幫助。但它沒有看過我沒提供的檔案，也沒有真的執行失敗的測試，
因此不能誠實地告訴我修正已經通過。

現在，改成讓 coding agent 明確取得程式碼庫與命令執行環境的權限。系統就可以查看
相關檔案、執行測試、修改程式碼、觀察新的結果，再決定繼續或停止。其中一個現行的
coding agent 平台提供這類能力，包括編輯檔案、執行命令或程式碼，以及產生成果檔案。
[OpenAI 的文件說明了其中一種現行的託管方式。](https://developers.openai.com/api/docs/guides/agents-api/overview)

Agent 可能透過 LLM 決定該檢查哪個檔案，或先嘗試哪一種修改；它甚至可能使用和前一種
情況完全相同的 LLM。改變的不一定是模型，而是模型周圍的整個系統。

<!-- visual-id: llm-agent-comparison -->
| 面對同一個除錯要求 | 單獨的 LLM | 具有權限的 coding agent |
|---|---|---|
| 能查看的證據 | 只有要求中提供的上下文 | 系統開放的程式碼庫檔案與命令結果 |
| 最先產生的內容 | 說明、patch 建議，或行動建議 | 一個可由外圍軟體執行的下一步建議 |
| 誰修改程式碼庫 | 人或另一個應用程式 | 外圍的 Agent 軟體透過允許的工具執行 |
| 新證據怎麼回來 | 必須有人在另一次請求中送回 | 工具結果可以作為觀察傳回系統 |
| 能誠實交付的結果 | 建議或尚未執行的 patch | 修改過的工作區加上可查驗證據——或清楚說明失敗 |

表頭裡的「具有權限」很重要。Agent 不能隨意讀取或修改任何東西，只能透過系統提供的
存取範圍與工具行動。

## 聊天框會把界線藏起來

當我不再只靠使用者介面判斷產品時，這個差異才真正清楚。一個單純的聊天機器人和一個
能力很強的 Agent，都可能只呈現為一個文字輸入框。光看對話外觀，不會知道工作究竟
在哪裡發生。

我會改問：

- 模型只是回傳內容，還是有外圍系統真的採取了行動？
- 行動結果有沒有成為下一個決策的證據？
- 誰保留任務狀態、檢查權限，並決定繼續或停止？

OpenAI 目前的實作指南也畫出類似界線：不控制任務執行的簡單聊天機器人和單次 LLM
應用程式，不算 Agent；Agent 會在一個更大的系統裡，結合模型決策、工具與防護機制。
[這份指南把它描述成系統層級的設計選擇。](https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents/)

不過，這仍然不是全世界通用的認證標準。*Agent* 依舊是用法寬鬆的產品詞彙，真實系統
也分布在連續的光譜上。這些問題的價值，在於它們能揭露一個標籤可能藏起來的責任。

## 能採取行動，也讓錯誤的後果更大

把 LLM 接上工具，不會讓它的判斷自動變正確。真正改變的是：判斷錯誤時，會有什麼
事情發生。

錯誤的說明可能浪費我的時間；錯誤的 Agent 行動則可能改錯檔案、送錯訊息、花掉金錢，
或沿著錯誤假設一再重試。觀察結果可以幫系統發現並修正錯誤，但回饋迴圈同樣可能重複
並放大錯誤。

所以真正有用的比較，不是「受限制的 LLM」對上「聰明的 Agent」。Agent 繼承模型的
優點與缺點，再加上存取權、狀態、回饋與真實後果。正因如此，權限、證據與停止條件
都是產品的一部分，而不是可有可無的裝飾。

<!-- lesson-layer: advanced -->

## Tool call 還沒有真的完成工作

這是我最常看到被混在一起的技術邊界。

LLM 可以回傳結構化的 tool call，例如「執行這個測試」。這個輸出描述的是一個請求的
行動。對 client-side 工具來說，外圍應用程式仍然必須驗證請求、執行命令、收集結果，
再把結果送回下一次模型呼叫。OpenAI 目前的 function calling 文件，明確把它定義為
應用程式與模型之間的多步驟交換。
[真正執行函式的是應用程式，不是模型回覆。](https://developers.openai.com/api/docs/guides/function-calling)

<div class="agent101-wide-diagram" markdown="1">

```mermaid
sequenceDiagram
    %% visual-id: tool-call-execution-boundary
    accTitle: 從模型 tool call 到實際執行之間的界線
    accDescr: 使用者把任務交給 Agent runtime。Runtime 請模型提出下一步，檢查並執行 tool call，把觀察結果送回模型，最後附上證據回報結果。
    actor User as 使用者
    participant Runtime as Agent runtime
    participant Model as LLM
    participant Tool as 允許的工具
    User->>Runtime: 修好失敗的測試
    Runtime->>Model: 任務、上下文與可用行動
    Model-->>Runtime: 建議 tool call：執行測試
    Runtime->>Runtime: 檢查權限與限制
    Runtime->>Tool: 執行允許的命令
    Tool-->>Runtime: 傳回測試輸出
    Runtime->>Model: 新觀察與更新後的上下文
    Model-->>Runtime: 下一個行動或最終答案
    Runtime-->>User: 結果與證據
```

</div>

有些供應商會在自己的基礎設施上託管工具，因此整個交接過程可能藏在單一 API 後面。
這項責任並沒有消失，只是移進供應商的產品邊界裡。

這也說明了為什麼模型可以「描述」一個從未發生的成功行動。談論行動的文字不是執行
證據；命令結果、變更後的檔案、交易紀錄，或其他來自環境的觀察才是。

## 同一個模型可以待在不同產品裡

看見這些界線後，幾種容易混淆的情況就簡單多了：

- 聊天應用程式可以反覆呼叫 LLM，但每個下一步都由人下指令。光是多輪對話，不會讓它
  自動成為 Agent。
- LLM 可以提出 tool call，卻沒有權限執行。光有工具語法，不能證明行動真的發生。
- Agent 有時只採取一個行動就完成任務。最低步驟數並不是有用的定義。
- 兩個 Agent 即使使用相同模型，也可能因為工具、指令、權限、保存狀態與停止條件不同，
  而有完全不同的行為。

Anthropic 目前的 managed agents 研究，替這些責任取了很直觀的名稱：模型與呼叫模型的
迴圈形成決策端，工具與 sandbox 則形成執行端。實際架構可能不同，但「決定」與「執行」
之間的分工相當穩定。
[Anthropic 用「大腦」與「雙手」描述這條界線。](https://www.anthropic.com/research/managed-agents)

第四章會再仔細拆解模型外圍的 harness。現在只需要記住：模型能力不會決定 Agent 的
全部表現。

## 我想留下的筆記

現在遇到新的 AI 產品時，我不再只問「它用了哪個模型？」還會繼續問：

1. 哪些上下文會傳給模型？
2. 外圍系統實際能執行哪些行動？
3. 每次行動後，會傳回什麼證據？
4. 誰控制狀態、權限、重試與停止？
5. 在相信它宣稱的結果前，我能檢查什麼？

LLM 當然非常重要。它可能承擔大部分的理解與決策工作。但 Agent 是整個有明確界線的
系統，負責把那些模型輸出轉成受到控制的實際工作。

因此，我最短的版本仍然成立，只要在頁邊補上一行註記：

> **LLM 產生輸出，Agent 把工作往前推進——而真正對所發生事情負責的，是整個系統，
> 不只是模型。**

## 參考資料

- Google for Developers，
  [“Introduction to Large Language Models”](https://developers.google.com/machine-learning/crash-course/llm)，
  於 2026-11-27 存取。
- OpenAI，
  [“A practical guide to building agents”](https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents/)，
  於 2026-01-15 發布；於 2026-11-27 存取。
- OpenAI API 文件，
  [“Function calling”](https://developers.openai.com/api/docs/guides/function-calling)，
  於 2026-11-27 存取。
- OpenAI API 文件，
  [“Agents API”](https://developers.openai.com/api/docs/guides/agents-api/overview)，
  於 2026-11-27 存取。
- Anthropic，
  [“Scaling Managed Agents: Decoupling the brain from the hands”](https://www.anthropic.com/research/managed-agents)，
  於 2026-04-08 發布；於 2026-11-27 存取。
