# 什麼是 Agent？

[English](index.md)

*Uncle Jack（傑克叔叔）的 Agent 筆記 · 更新於 2026-11-27 · 約 7 分鐘*

<!-- lesson-layer: plain -->

## 先說結論

這是我目前找到最短、又還算有用的定義：

> AI Agent 是一個有明確界線的軟體系統。它會朝目標前進、選擇行動、
> 觀察結果，再利用那些結果決定下一步——或者決定何時停止。

這裡最重要的字不是 *AI*，而是「**系統**」。

聊天回覆可以很有用，卻不一定是 Agent。Agent 真正不同的地方，在於工作不必隨著
第一個答案結束。系統可以採取行動、查看發生了什麼，再讓新證據改變下一步。

這是一個方便實作與判斷的工作定義，不是官方認證標準。不同產品與研究對 *Agent*
的用法仍然很寬鬆。我只會在這個標籤能指出可觀察的共同模式，而不只是讓功能聽起來
更厲害時使用它。

## 我在兩種差很多的工作裡看到同一個模式

先想像一個需要大量資料來源的研究問題。OpenAI 把 **Deep research** 描述為研究
Agent：它會掃描許多來源、整合找到的資訊，再回傳附有引用的結構化報告。人提供研究
目標；系統執行一連串研究行動；最後的報告提供可以查核的證據。這已經不只是產生一段
孤立的文字。[OpenAI 在這裡說明目前的產品行為。](https://academy.openai.com/public/clubs/work-users-ynjqu/resources/deep-research)

再看軟體開發。Anthropic 分析了從 2025-10 到 2026-04 約 400,000 筆互動式
**Claude Code** session。在典型 session 裡，人做了約 70% 的規劃決策，也就是要做
什麼；Claude 則做了約 80% 的執行決策，也就是怎麼做。行動包括讀取與編輯檔案、
執行命令；可以查驗的訊號則包括測試與 Git 活動。這是供應商對自家產品進行的觀察
研究，不能證明所有 coding agent 都是如此，但它把人與 Agent 的工作分界呈現得很
清楚。[Anthropic 公開了研究方法與限制。](https://www.anthropic.com/research/claude-code-expertise)

研究與寫程式看起來幾乎沒有相似之處，底下卻有同一個形狀：

- 人先交給系統一個目標；
- 系統有不只一個可能的下一步；
- 它會對資訊或工作環境採取行動；
- 環境會傳回結果；
- 那個結果可以影響接下來的行動；以及
- 系統最後會完成、安全地失敗，或交還控制權。

這裡重要的不是產品名稱，而是可以反覆使用的回饋關係。

## 最值得記住的小迴圈

```mermaid
flowchart TD
    %% visual-id: agent-decision-loop
    accTitle: 有界線的 Agent 決策迴圈
    accDescr: 系統從目標與限制出發，採取允許的行動並觀察結果，再決定繼續、帶著證據完成，或停下來請求人類協助。
    goal[目標與限制] --> choose[選擇允許的行動]
    choose --> act[在環境中採取行動]
    act --> observe[觀察結果]
    observe --> decide{接下來呢？}
    decide -->|繼續| choose
    decide -->|完成| finish[回傳附有證據的結果]
    decide -->|受阻或有風險| human[停止或請求人類協助]
```

先一路往下讀到判斷點，再看那條繞回「選擇允許的行動」的箭頭。這條回頭箭頭才是
整張圖的核心。Agent 不是單純產生更多文字，而是利用剛才發生的結果選擇下一步。

另外兩條分支也同樣重要。無法判斷工作已完成的系統，可能永遠浪費時間；遇到阻礙或
風險時無法停止的系統，則可能把小錯誤放大成大問題。

## 自由更多，不等於更好

我以前會把 *agentic* 理解成「更自主」，再把「更自主」直接理解成「更好」。這個
捷徑放進真實工作後，很快就站不住腳。

如果每一步早已確定，而且每次都適用同一條規則，一般程式通常更容易預測、測試與
維運。Microsoft 目前的指引也做出相同區分：結構固定、可以預測的工作通常適合傳統
自動化；需要系統動態選擇或協調行動的工作，則可能適合 Agent。
[這份指引也強調明確權限，以及高風險行動前的人類核准。](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ai-agents/executive-strategy)

因此，Agent 不只需要行動，也同樣需要界線。仍然要有人決定它能存取什麼、可以採取哪些
行動、能花多少時間或金錢、什麼算成功，以及何時必須由人接手。

我現在會在頁邊寫下這句話：**只有當系統能觀察到足夠證據來做決定，而且證據不足時
能安全停下來，我們才應該把那個決定交給它。**

<!-- lesson-layer: advanced -->

## 把標籤拆開來看

當產品稱自己為 Agent 時，我會檢查六個可以觀察的性質：

1. **目標：** 是否有明確任務，以及可辨認的進展定義？
2. **選擇：** 系統能否選擇下一步，而不只是照著固定路徑走？
3. **觀察：** 行動之後，環境是否會傳回資訊？
4. **狀態：** 後續決策能否使用先前的相關結果？
5. **控制邊界：** 權限、預算與核准是否會限制行動？
6. **結束條件：** 系統能否完成、失敗，或交還控制權？

這是一副診斷用的眼鏡，不是業界標準。只在兩個安全行動之間選擇的小系統，和修改
整個程式碼庫的 coding agent，都可能符合定義，但兩者的能力與風險差距很大。

<!-- visual-id: real-agent-patterns -->
| 可觀察性質 | Deep research | Claude Code |
|---|---|---|
| 目標 | 回答需要大量來源的研究問題 | 完成軟體或知識工作任務 |
| 行動選擇 | 選擇研究步驟與來源 | 選擇檔案、修改、命令、測試或其他執行步驟 |
| 觀察 | 查閱來源傳回的資訊 | 檔案、命令結果、測試與程式碼庫狀態 |
| 進度證據 | 附有引用的結構化報告 | 測試或 Git 活動等可查驗成果 |
| 人類邊界 | 人負責界定問題並審查報告 | 人通常保留的規劃決策多於執行決策 |

這張表不是在宣稱每一次執行都會成功。它要呈現的是：兩個產品即使工具、環境與風險
都不同，仍然可能共享同一種 Agent 模式。

## 模型只是其中一部分

AI 模型可以提出下一個行動，卻不會靠自己變成真正運作的 Agent。模型周圍還需要某些
東西提供指令、開放允許的行動、實際執行、傳回觀察結果、保留相關狀態、強制執行限制，
並決定何時把控制權交回給人。

這套外圍機制重要到值得在後面的章節單獨討論。目前先記住一條簡單界線：**模型協助
選擇；系統控制哪些事情真的可以發生。**

這也解釋了為什麼使用相似模型的兩個產品，行為仍然可能差很多。它們的可用行動、
權限、保存狀態、驗證方式與停止條件可能完全不同。

## 留下這七個問題

*Agent* 這個詞比 LLM 產品早了幾十年。Michael Wooldridge 與 Nicholas R. Jennings
在 1995 年的綜述裡，已經討論過位於環境中的 Agent：它採取行動，而環境會產生可觀察
的後果。今天的產品早已不同，但這層關係依然有用。

下次再遇到一個「AI Agent」，我會問：

1. 它實際收到的目標是什麼？
2. 它能選擇哪些行動？
3. 行動後會傳回什麼真實結果？
4. 哪些先前結果會影響後續決策？
5. 誰限制權限、成本、時間與重試次數？
6. 什麼證據才算完成？
7. 它何時必須停止並交還控制權？

這些問題有具體答案時，*Agent* 才是有用的技術描述。缺少答案，通常表示這個標籤
藏著一次性的模型回覆、固定自動化，或還沒被定義的風險。接下來兩篇筆記——**LLM vs
Agent** 與 **Agent vs Workflow**——會把這幾個鄰近概念分開。

## 參考資料

- Google for Developers，
  [“Machine Learning Glossary: Agentic”](https://developers.google.com/machine-learning/glossary/agent)，
  於 2026-11-27 存取。
- Microsoft，
  [“AI agent adoption strategy”](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ai-agents/executive-strategy)，
  於 2026-11-27 存取。
- OpenAI Academy，
  [“Deep research”](https://academy.openai.com/public/clubs/work-users-ynjqu/resources/deep-research)，
  於 2026-09-02 更新；於 2026-11-27 存取。
- Anthropic，
  [“Agentic coding and persistent returns to expertise”](https://www.anthropic.com/research/claude-code-expertise)，
  於 2026-06-16 發布；於 2026-11-27 存取。
- Michael Wooldridge 與 Nicholas R. Jennings，
  [“Intelligent Agents: Theory and Practice”](https://doi.org/10.1017/S0269888900008122)，
  *The Knowledge Engineering Review*，1995。
