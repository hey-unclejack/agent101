# LLM 與 Agent

*Uncle Jack 的 Agent 筆記 · 更新於 2026-12-02 · 約 7 分鐘*

<!-- lesson-layer: plain -->

## 答案取決於系統看得到什麼

假設我把一份收藏的書店職缺貼進對話，問「我收藏的職缺裡，哪一份有寫是日班？」這份職缺說明有列工作內容，但沒寫上班時間。

**大型語言模型（LLM）**經過大量資料訓練，可以回答問題、摘要文字。要理解它怎麼產生答案，可以先認識 **token**，也就是模型處理的文字片段。一個 token 可能是整個單字、一部分單字或標點。模型會根據收到的文字，估算接下來哪些片段比較可能出現。[Google 的大型語言模型入門](https://developers.google.com/machine-learning/crash-course/llm)

在第一個對話裡，模型可以回答「你貼的職缺沒寫上班時間」，也有足夠的資訊摘要這份職缺。想比較其他收藏，我還得把那些職缺說明貼進來。

## 同樣的問題，這次可以查收藏

現在換成我允許一個求職 Agent 查詢收藏的職缺。它可以請應用程式查資料，再根據查到的內容回答。在這個虛構例子中，它找到另一份職缺，是明確寫著日班的客服工作。它可以指出是哪一份，並說明書店的上班時間仍然未知。

兩個對話可以使用同一個 LLM。差別在於系統能取得哪些資料、能做哪些事。

<!-- visual-id: llm-agent-comparison -->
| 同樣在問日班職缺 | 模型收到一份貼上的職缺 | Agent 可以查收藏職缺 |
|---|---|---|
| 一開始有什麼資料 | 書店職缺說明 | 書店職缺說明與搜尋入口 |
| 系統能做什麼 | 根據貼上的文字回答 | 查詢收藏並查看結果 |
| 新資料怎麼進來 | 我可以再貼一份職缺 | 應用程式把查詢結果交給模型 |
| 證據支持的答案 | 「書店職缺沒寫上班時間。」 | 「收藏裡的客服職缺寫了日班。書店職缺的班別未知。」 |

如果我只想摘要一份職缺，把它貼進去就夠了。當查找和比較本身會花時間，我才會用 Agent。答案仍取決於我收藏了哪些職缺，以及這次查到了什麼。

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

錯誤的說明可能浪費我的時間。Agent 還可能查錯一組收藏職缺，或重複做一次已知沒有幫助的查詢。搜尋結果可以幫它發現並修正錯誤，但反覆搜尋也可能浪費時間。

所以真正有用的比較，不是「受限制的 LLM」對上「聰明的 Agent」。Agent 繼承模型的
優點與缺點，再加上存取權、狀態、回饋與真實後果。正因如此，權限、證據與停止條件
都是產品的一部分，而不是可有可無的裝飾。

<!-- lesson-layer: advanced -->

## Tool call 還沒有真的完成工作

這是我最常看到被混在一起的技術邊界。

LLM 可以回傳結構化的 tool call，例如「查詢收藏裡的日班職缺」。這個輸出描述模型希望執行的動作。工具由應用程式提供時，應用程式會檢查請求、實際查詢，再把結果送回下一次模型呼叫。OpenAI 目前的 function calling 文件，明確把它定義為
應用程式與模型之間的多步驟交換。
[真正執行函式的是應用程式，不是模型回覆。](https://developers.openai.com/api/docs/guides/function-calling)

```mermaid
sequenceDiagram
    %% visual-id: tool-call-execution-boundary
    accTitle: 從模型 tool call 到實際執行之間的界線
    accDescr: 使用者把任務交給 Agent runtime。Runtime 請模型提出下一步，檢查並執行 tool call，把觀察結果送回模型，最後附上證據回報結果。
    actor User as 使用者
    participant Runtime as Agent runtime
    participant Model as LLM
    participant Tool as 允許的工具
    User->>Runtime: 找出收藏裡的日班職缺
    Runtime->>Model: 任務、上下文與可用行動
    Model-->>Runtime: 請求搜尋收藏職缺
    Runtime->>Runtime: 檢查權限與限制
    Runtime->>Tool: 搜尋收藏職缺
    Tool-->>Runtime: 傳回一份標明日班的職缺
    Runtime->>Model: 新觀察與更新後的上下文
    Model-->>Runtime: 最終答案
    Runtime-->>User: 答案與符合的職缺
```

有些供應商會在自己的基礎設施上託管工具，因此整個交接過程可能藏在單一 API 後面。
這項責任並沒有消失，只是移進供應商的產品邊界裡。

這也說明了為什麼模型可以「描述」一個從未發生的成功行動。談論行動的文字不是執行
證據。在這個例子中，應用程式實際查到的職缺才是證據。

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
- Anthropic，
  [“Scaling Managed Agents: Decoupling the brain from the hands”](https://www.anthropic.com/research/managed-agents)，
  於 2026-04-08 發布；於 2026-11-27 存取。
