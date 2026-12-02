# Agent 架構：Model 與 Harness

*Uncle Jack 的 Agent 筆記 · 更新於 2026-11-29 · 約 6 分鐘*

<!-- lesson-layer: plain -->

## 聊天畫面只是我們看得到的部分

我請旅行助理幫家人安排「去沖繩玩四天」。聊天視窗看起來很熟悉，但畫面背後發生什麼
事比較不容易注意到：有一部分理解需求，有一部分可能查詢最新旅行資訊，最後還要把答案
送回畫面。

這類旅行服務已經有人在打造。Google Cloud 的案例介紹 SabreMosaic Concierge IQ，說它是
一種可以協助旅客規劃、預訂和管理行程的對話服務。案例指出，它使用 Gemini 模型、Google
Maps Platform 和 SabreMosaic API，並由 Virgin Australia 率先採用。Sabre 沒有公開完整的
內部設計，所以我用這個案例說明實際旅行服務會做哪些事，不代表我知道它內部的元件如何
連接。
[Google Cloud 的 Sabre 案例](https://cloud.google.com/customers/sabre)

先把工作分開看。旅客輸入需求、查看結果的地方是**聊天介面**。**模型**負責理解需求，
也可以提出需要查詢的資料。**Harness**（負責協調模型與工具互動的 Agent 執行機制）會把
請求送給模型、把模型提出的查詢轉給已連接的服務，再把結果帶回來。航班或地圖服務提供
實際資訊。

各家對 harness 包含哪些責任的劃分不完全相同。本文特別把它和聊天介面、旅行服務區分開來。
有些產品把這些工作分成不同服務，有些則把幾種責任包在同一個產品裡。

```mermaid
flowchart TB
    %% visual-id: travel-agent-system-map
    accTitle: 旅行規劃聊天服務背後的元件
    accDescr: 旅客在旅行聊天介面輸入需求。聊天介面把任務交給 Harness，由 Harness 負責協調語言模型與已連接的旅行工具或服務。模型可以回答或提出查詢；旅行服務透過 Harness 傳回最新資訊。Harness 把整理好的計畫送回聊天介面，再由介面顯示給旅客。產品可能會在聊天介面和 Harness 之間另外加入軟體服務。這是簡化的概念圖，不代表 SabreMosaic 或其他具名產品未公開的架構。
    traveler([旅客：提出旅行需求]) --> chat[旅行聊天介面：輸入需求、查看行程]
    chat -->|旅行需求| harness[Harness：協調模型與工具互動]
    harness -->|附上上下文的請求| model[(語言模型)]
    model -->|回答或查詢需求| harness
    harness <-->|查詢請求與最新資訊| services[旅行服務：航班、地圖、訂位]
    harness -->|計畫與選項| chat
    chat -->|顯示結果| traveler
```

由上往下看這張圖：旅客看到的是聊天介面；模型和 Harness 在背後負責不同工作，外部服務
則提供模型自己無法查到的資訊。這張圖刻意簡化了實際系統。有些產品會在聊天介面和
Harness 之間加入另一個軟體服務；有些則會合併這些責任。

如果我只想找幾個旅行地點的靈感，模型可能就夠用了。若要查最新票價、班次或進行預訂，
產品就需要連接掌握那些資料的旅行服務。

這個差別在回答聽起來很肯定時很重要。模型可以寫出看似合理的行程，即使它沒有查過航班
是否還有座位。外部服務可以提供最新資訊，但價格和機位仍可能在旅客預訂前改變。聊天畫面
看起來像單一產品，但實際能做什麼，取決於周圍的軟體能連接哪些服務。

我記下的重點是：**模型負責理解；Harness 把模型接上工具；聊天介面讓使用者提出任務並
查看結果。**

<!-- lesson-layer: advanced -->

## 一種有文件說明的責任劃分

**Harness** 是好用的技術名稱，但不同產品劃分軟體責任的方式不完全相同。Anthropic 把
harness 描述為呼叫模型並轉送工具請求的迴圈。Cloudflare 目前的 Agents 文件也把 harness
描述為負責協調模型呼叫、工具執行和結果回傳的機制。這些是供應商各自的定義，不代表每個
產品都必須採用相同架構。
[Anthropic 的 Managed Agents 設計](https://www.anthropic.com/research/managed-agents)

[Cloudflare 的 Harness 文件](https://developers.cloudflare.com/agents/concepts/harness/)

OpenAI 的 Agents API 文件清楚展示了一種分工方式：

- **Harness**：在 OpenAI 代管的架構中，負責協調模型與工具互動，並保存工作階段。
- **Application server（應用程式伺服器）**：把 Agent 接到產品。它送出任務、接收進度與
  結果，也會處理由應用程式提供的 function tools。
- **Tools and services（工具與服務）**：讓模型能請求外部工作。工具是可以呼叫的功能；
  旅行或地圖服務則是實際提供資訊或執行工作的系統。
- **Execution environment（執行環境）**：可選的工作空間，用來執行命令或處理檔案。若任務
  只需要連接外部服務，可能不需要這個環境。

這是 OpenAI 的代管 API 設計，不是 SabreMosaic 的架構圖。它也說明為什麼不能把「模型周圍
的所有東西」都叫做 Harness：產品畫面和應用程式伺服器可以是不同的責任。在實際產品中，
同一個服務可能同時負責多項工作，因此要看文件如何劃分責任，而不是從聊天視窗猜內部架構。
[OpenAI 的 Agents API 架構](https://developers.openai.com/api/docs/guides/agents-api/architecture)

旅行助理也說明了 Harness 和像電腦一樣的工作空間並不相同。產品可能需要查詢路線或票價，
但不一定要執行程式或開啟檔案。其他任務可能需要執行環境；許多任務則不需要。系統應依
任務需要提供能力，不必把每個 Agent 都當成程式開發工具。

第 5 章先看一次模型請求與回覆，第 6 章再看這個過程如何反覆進行。這一章先記住責任界線：**Harness 管理模型與
工具的互動；產品則負責讓使用者提出任務並收到結果。**

## 參考資料

- Google Cloud，[“Sabre shapes the future of travel with Google Cloud AI and agentic AI”](https://cloud.google.com/customers/sabre)，於 2026-11-29 存取。
- Anthropic，[“Scaling Managed Agents: Decoupling the brain from the hands”](https://www.anthropic.com/research/managed-agents)，於 2026-04-08 發布；於 2026-11-29 存取。
- Cloudflare，[“Harness”](https://developers.cloudflare.com/agents/concepts/harness/)，最後更新於 2026-11-10；於 2026-11-29 存取。
- OpenAI API 文件，[“Agents API architecture”](https://developers.openai.com/api/docs/guides/agents-api/architecture)，於 2026-11-29 存取。
