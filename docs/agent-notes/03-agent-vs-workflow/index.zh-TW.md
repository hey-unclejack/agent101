# Agent 與工作流程

*Uncle Jack 的 Agent 筆記 · 更新於 2026-11-27 · 約 7 分鐘*

<!-- lesson-layer: plain -->

## 我一開始把界線畫錯了

我以前會把工作流程（workflow）放在一邊，把 AI Agent 放在另一邊：

- 工作流程照規則走；
- Agent 使用 AI。

這條界線很快就站不住腳。工作流程可以在每一步呼叫 LLM，也可以分支、循環、平行執行
任務和呼叫工具。Agent 周圍仍然需要一般程式碼。真正有用的差異，不在於有沒有 AI。

更好的問題是：**誰決定接下來要做什麼？**

這篇筆記裡，我用「確定性工作流程」指稱由程式碼與明確規則預先定義可能路徑的系統；
「Agent 導向」則表示 Agent 會根據目前觀察到的結果，在執行時選擇下一個允許的行動。

這不是全世界統一的命名標準。*Workflow* 也可以泛指整段工作，其中當然可能包含 Agent
執行的部分。因此，這些限定詞比標籤本身更重要。

## 正常案例不再正常時，差異就出現了

想像一位顧客提出退款要求。

一般情況下，步驟可能早已確定：找到訂單、檢查購買日期與商品類別、套用退款政策，
最後準備允許的回覆，或把例外轉交出去。程式碼可以清楚表達這些分支。LLM 也許會擷取
顧客的退款原因，或草擬一封友善回覆，但接下來要執行哪個步驟，仍然由工作流程決定。

現在換成一個少見案例：訂單只送達一部分、付款系統出現兩種狀態，而且顧客的訊息提到
客服在較早對話裡做過某項承諾。這時，有用的下一步不再明顯。客服 Agent 可以根據傳回
的證據，選擇查看訂單紀錄、付款狀態、政策文件或歷史對話，再讓每次結果改變下一步。

OpenAI 目前的 Agent 指南把退款核准列為一項客服任務；其中的例外與依上下文做判斷，
可能使確定性規則難以維護。
[這份指南建議在傳統規則式方法難以處理時考慮 Agent。](https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents/)

### 同一筆退款要求的兩種處理方式

兩種設計都從同一筆退款要求開始，最後也都會進入同一類核准關卡。兩張流程圖分開呈現，
因為它們是兩種替代設計，不是系統在執行時選擇要採用哪種架構。正文欄位有足夠空間
時，兩張圖會並排顯示。欄位較窄時，兩張圖會依閱讀順序上下排列。

<div class="agent101-flow-comparison" markdown="1">

<div class="agent101-flow-panel" markdown="1">

#### 確定性工作流程

```mermaid
flowchart TB
    %% visual-id: deterministic-refund-workflow
    accTitle: 退款要求的確定性工作流程
    accDescr: 工作流程會取得訂單，檢查購買日期與商品類別。菱形判斷書面政策是否允許退款。允許時準備退款；不允許或不明確時轉交例外。兩條路徑都會進入驗證或核准，再執行核准的行動或交還控制權。
    request[退款要求] --> retrieve[取得訂單]
    retrieve --> fields[檢查購買日期與商品類別]
    fields --> policy{書面政策是否允許退款？}
    policy -->|允許| prepare[準備允許的退款]
    policy -->|不允許或不明確| exception[轉交例外]
    prepare --> validate[驗證，並在需要時取得核准]
    exception --> validate
    validate --> result[執行核准的行動或交還控制權]
```

</div>

<div class="agent101-flow-panel" markdown="1">

#### Agent 導向流程

```mermaid
flowchart TB
    %% visual-id: agent-directed-refund-process
    accTitle: Agent 導向的退款調查流程
    accDescr: Agent 會接收退款要求、調查目標與限制。執行時，Agent 從訂單紀錄、付款狀態、政策文件或歷史對話中選擇來源，再檢查所選來源並記錄結果。Agent 判斷證據是否足夠；不足時選擇其他來源，足夠時提出處理建議。產生結果前仍會先驗證或取得核准。
    request[退款要求] --> goal[接收調查目標與限制]
    goal --> choose{接下來要查哪個允許的來源？}
    choose -->|訂單、付款、政策或歷史對話| inspect[檢查所選來源並記錄結果]
    inspect --> enough{證據足以提出處理建議嗎？}
    enough -->|不夠| choose
    enough -->|足夠| recommend[提出處理建議]
    recommend --> validate[驗證，並在需要時取得核准]
    validate --> result[執行核准的行動或交還控制權]
```

</div>
</div>

工作流程的分支由書面政策預先定義。Agent 則會從訂單紀錄、付款狀態、政策文件與歷史
對話中選擇要查的證據，再根據結果判斷是否繼續調查。驗證或核准步驟控制是否真的執行
退款。可以調查，不代表有權未經檢查就動用資金。

## 工作流程可以使用 LLM，仍然只是工作流程

這是我最想留下來的細節。

假設客服處理管線每次都做同樣的事：

1. 使用 LLM 分類要求；
2. 把退款要求送進退款分支；
3. 使用 LLM 摘要顧客訊息；
4. 套用政策規則；以及
5. 草擬回覆。

模型產生的文字可能每次不同，但控制路徑仍然是預先定義的。Microsoft 目前的 Agent
應用程式指引也畫出相同界線：在確定性工作流程裡，LLM 可以處理其中一個步驟，但步驟
順序、分支、平行執行與錯誤處理仍由程式碼控制。
[相對地，Agent loop 會讓 LLM 在執行時選擇工具、順序與何時完成。](https://learn.microsoft.com/en-us/azure/durable-task/sdks/durable-agents-patterns)

因此，「包含 LLM」或「具有好幾個步驟」都不足以判斷一個系統是 Agent。只要循環與
重試條件由程式碼定義，它們也可以完全是確定性的。

## 適應力需要付出代價

當案例穩定、決策規則已知，而且人們需要清楚查驗某條路徑為何執行時，工作流程通常是
更好的設計。它的路由邏輯通常更容易測試與稽核，成本與延遲也通常更容易估算。

當任務是開放式的，而且中間證據應該改變下一個要執行的能力時，Agent 才開始顯得有用。
這份彈性也會帶來更不固定的行為、可能增加的模型呼叫、更困難的除錯，以及過早停止或繞太久
的新風險。

Google 目前的架構指引建議：對可以預測或結構高度固定的工作，特別是在乎延遲與推論
成本時，應考慮非 Agent 設計。
[這份指引首先就會詢問：任務能否透過預先定義的步驟完成？](https://docs.cloud.google.com/architecture/choose-design-pattern-agentic-ai-system/)

我現在的白話原則是：

> **當你能安全描述整條路徑時，使用工作流程。當你無法預測路徑，卻能限制選項並判斷
> 結果時，再使用 Agent。**

<!-- lesson-layer: advanced -->

## Control flow 才是技術上的界線

*Control flow* 指的是「哪一個步驟接著執行」的決定規則。查看這項責任由誰掌握，比計算
prompt、工具、分支或模型呼叫次數更可靠。

<!-- visual-id: workflow-agent-control-comparison -->
| 系統性質 | 確定性工作流程 | Agent 導向流程 |
|---|---|---|
| 下一步由誰決定 | 程式碼與明確規則 | Agent 在指令與允許行動的範圍內決定 |
| LLM 的角色 | 執行一個或多個預先定義的步驟 | 解讀狀態，選擇下一個行動或結束 |
| 路徑 | 在設計階段列舉 | 執行時根據觀察選擇 |
| 控制路徑的可預測性 | 可能的分支與路由規則已預先定義；可變的步驟輸出仍可能選到不同分支 | 行動路徑本身在執行時選擇，因此可能不同 |
| 常見失敗 | 缺少規則、走錯分支或未處理例外 | 選錯工具、證據薄弱、過早停止或無效循環 |
| 最適合 | 決策已知、穩定且需要高度稽核的工作 | 無法完整預測有用步驟的開放式工作 |

這張表不是說工作流程的每個輸出都具有確定性。如果其中一步呼叫 LLM，那一步仍然可能
每次不同，也可能因此選到不同分支。預先定義的是外圍拓撲：有哪些分支、哪些條件可以
觸發它們、哪些檢查一定會執行，以及例外可以送到哪裡。

反過來的限定也同樣重要。Agent 導向流程仍然依賴確定性程式碼來執行工具、強制套用
硬性限制、保存狀態並交還控制權。「Agent 導向」描述的是任務層級的選擇，不是整個
系統都只由模型決定。

## 混合設計往往才是真正的設計

當責任被拆開後，退款例子會更接近真實系統：

1. 確定性工作流程先驗證要求並收集必要 ID。
2. Agent 只調查模糊的證據，再提出處理建議。
3. 確定性檢查會依照政策與資料驗證這項建議。
4. 人負責核准高影響的例外，或推翻其處理決定。
5. 工作流程執行交易並記錄結果。

Microsoft 目前的 Agent 設計框架建議：由確定性流程處理政策驅動、高影響或不可逆的程序，
同時也描述了由 Agent 準備上下文與建議，再交給人核准的做法。
[它明確提醒，不要把工作過度結構化，也不要讓工作缺乏足夠結構。](https://learn.microsoft.com/en-us/microsoft-copilot-studio/guidance/agent-design-canvas-framework)

這不是勉強接受的折衷，而是把每種控制方式放在它最擅長的位置。工作流程保護已知且
不能破壞的條件；Agent 則把彈性用在難以寫成有效決策樹的部分。

這也解釋了為什麼產品架構圖有時很難分類。Agent 可以只是更大工作流程裡的一個步驟；
Agent 也可以把確定性工作流程當成工具呼叫；工作流程甚至可以按照固定順序呼叫多個
Agent。整個產品未必能被放進單一盒子，但每一條控制邊界都可以被拆開判斷。

## 加入 Agent 選擇前，先問三個問題

我現在會按照這個順序檢查設計：

1. **我們能否安全地列出步驟與分支？** 如果可以，先從工作流程開始。適合的步驟裡
   仍然可以使用 LLM。
2. **新證據是否應該改變下一個行動，而且這些變化無法合理列舉？** 如果是，Agent 的
   額外彈性可能值得付出代價。
3. **我們能否驗證結果並限制可用行動？** 如果不能，答案不是「給它更多自主性」，
   而是這項任務還不適合獨立執行。

Anthropic 在 2024 年提出的知名說法，使用了幾乎相同的架構界線：工作流程走預先定義
的程式碼路徑，Agent 則動態引導自己的處理過程與工具。該頁面目前已提醒工具生態有所
改變，所以我只引用這個穩定概念，不把它當成最新實作指南。
[文章也建議，只有在簡單方法不足時才增加複雜度。](https://www.anthropic.com/research/building-effective-agents)

最後留下的筆記很短：

> **已知的路徑就保持確定性。只把 Agent 的選擇能力花在真正值得的未知上。**

## 參考資料

- Microsoft Learn，
  [“Agentic application patterns”](https://learn.microsoft.com/en-us/azure/durable-task/sdks/durable-agents-patterns)，
  於 2026-05-05 更新；於 2026-11-27 存取。
- OpenAI，
  [“A practical guide to building agents”](https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents/)，
  於 2026-01-15 發布；於 2026-11-27 存取。
- Google Cloud，
  [“Choose a design pattern for your agentic AI system”](https://docs.cloud.google.com/architecture/choose-design-pattern-agentic-ai-system/)，
  於 2026-11-13 審查；於 2026-11-27 存取。
- Microsoft Learn，
  [“Use the agent design framework”](https://learn.microsoft.com/en-us/microsoft-copilot-studio/guidance/agent-design-canvas-framework)，
  於 2026-02-24 更新；於 2026-11-27 存取。
- Anthropic，
  [“Building effective agents”](https://www.anthropic.com/research/building-effective-agents)，
  於 2024-12-19 發布；於 2026-11-27 存取。
