# 17. MCP 與外部能力

*Uncle Jack 的 Agent 筆記 · MCP 規格 `2026-07-28` · Python SDK `2.3.0` · 資料查閱日期：2026-12-02 · 約 9 分鐘*

MCP 不會替 Agent 裝上一個新大腦。它提供一種共通方式，讓 AI 應用程式連接其他程式提供的資料和操作。

<!-- lesson-layer: plain -->

## Northstar 得查詢對話框以外的資料

[第 12 章](../12-skills-and-on-demand-knowledge/index.zh-TW.md)裡，Northstar Books 求職助手把一筆已收藏的職缺和我的偏好做比較。這次我請同一個助手找台北的職缺。資料可能來自求職網站、公司的招募系統，或整理職缺資訊的服務。

AI 應用程式需要一種方式，向外部服務查詢資料，再把答案帶回來。若每個應用程式都自行連接每個服務，雙方就可能各自發明一套連接方式。這裡的 connector（連接器）是負責在兩個系統之間轉換訊息的部分。連接器愈多，相同的整合工作也愈容易重複出現。

**Model Context Protocol**，簡稱 **MCP**，定義了 AI 應用程式和提供外部能力的程式之間，共用的請求與回覆方式。可以把它想成大家約定使用相同形狀的插頭：這能讓連接器比較容易製作，但不代表所有設備都能直接相容。應用程式和服務提供者仍要支援相同的協定和能力。([MCP 規格](https://modelcontextprotocol.io/specification/2026-07-28)。)

## Server 是通往其他系統的入口

在這個例子裡，Northstar 是 AI 應用程式。它連接一個提供求職搜尋能力的 MCP server。Server 可以和 Northstar 跑在同一台電腦上，也可以跑在其他地方。它會用自己連接的資料或服務處理請求，再把結果傳回來。

重點在這個邊界：MCP 說明應用程式和 server 如何交換資訊。它不規定應該使用哪個模型、不決定 Northstar 要查詢什麼，也無法保證職缺資料正確。MCP 也不會自動授權 Northstar 使用任何服務。應用程式仍要決定連接哪些服務，以及允許哪些操作。

當 AI 應用程式需要使用其他程式提供的資料或操作時，MCP 就能派上用場。如果任務不需要外部資訊或操作，共用協定就不一定有幫助。標準介面能減少重複的整合工作，但不保證每個應用程式都能使用每個 server。

<!-- lesson-layer: advanced -->

## 跟著一次求職查詢穿過連接邊界

目前的 MCP 規格描述了三種參與者。**Host** 是 AI 應用程式；應用程式內的 **MCP client** 負責使用協定；**MCP server** 則向 client 提供能力。Server 還可以連接其他服務或資料來源。([MCP 規格：總覽](https://modelcontextprotocol.io/specification/2026-07-28)。)

下方的時序圖呈現一個搜尋台北職缺的請求。我把模型內部的推理省略，因為 MCP 沒有定義 Host 如何使用模型。這篇文章後面的範例程式，會用 Server 本機保存的虛構資料取代實際的求職服務。

```mermaid
sequenceDiagram
    %% visual-id: mcp-job-search-request
    accTitle: 求職查詢經過 MCP client 與 server
    accDescr: 使用者請 AI Host 搜尋台北職缺。Host 將請求交給 MCP client。Client 請 MCP server 列出工具，並收到可用工具清單，接著呼叫 search_jobs 工具。Server 搜尋職缺服務，將符合條件的資料傳回 client。Client 再把結果交回 Host，由 Host 呈現給使用者。圖中沒有顯示模型推理或核准政策。
    actor User
    participant Host as AI 應用程式
    participant Client as MCP client
    participant Server as MCP server
    participant Jobs as 求職服務
    User->>Host: 搜尋台北職缺
    Host->>Client: 提出求職搜尋請求
    Client->>Server: 列出工具（tools/list）
    Server-->>Client: 可用工具清單
    Client->>Server: 呼叫 search_jobs（tools/call）
    Server->>Jobs: 搜尋台北職缺
    Jobs-->>Server: 符合條件的職缺
    Server-->>Client: 工具結果
    Client-->>Host: 傳回結果
    Host-->>User: 顯示職缺
```

`tools/list` 和 `tools/call` 是 MCP 的兩個操作名稱。前者讓 client 查出 server 目前提供哪些工具；後者請 server 執行其中一項，再傳回結果。在本機範例中，Server 直接用小型資料集搜尋，不會連到求職網站。

## Server 可以提供三種能力

MCP server 可以提供操作以外的能力。規格把 **tool** 描述為模型可以呼叫的函式；**resource** 是應用程式可以當作上下文使用的資料；**prompt** 則是使用者可以選用的訊息範本。協定不會要求所有 Host 都以相同方式呈現這些項目。([Tools](https://modelcontextprotocol.io/specification/2026-07-28/server/tools)、[resources](https://modelcontextprotocol.io/specification/2026-07-28/server/resources) 與 [prompts](https://modelcontextprotocol.io/specification/2026-07-28/server/prompts)。)

<!-- visual-id: mcp-server-capabilities -->
| Server 能力 | 提供什麼 | 常見使用方式 |
| --- | --- | --- |
| Tool | 一項操作，例如搜尋職缺 | 模型或 Host 請求執行 |
| Resource | 可協助回答的資料，例如已儲存的職缺 | Host 決定如何提供為上下文 |
| Prompt | 可重複使用的訊息範本，例如「依照我的偏好比較這項職缺」 | 使用者透過 Host 選擇或啟動 |

這些是常見的互動方式，並非介面規定。Host 可以自行決定如何呈現 resource 或 prompt。目前規格的安全原則指出，Host 呼叫 tool 前必須取得使用者明確同意；但 MCP 本身無法在協定層強制執行這項原則。第 8 章會說明權限設計；本章先記住，共用請求格式本身不會授予操作權限。([MCP 規格：安全與信任原則](https://modelcontextprotocol.io/specification/2026-07-28#security-and-trust--safety)。)

## 本機交換流程，不需要真的啟動 Agent

以下使用官方 MCP Python SDK `2.3.0`。同一個程式有兩種執行模式：Client 會啟動一個本機 Server 程序、查詢 `search_jobs` 工具、呼叫工具，再印出職缺。資料是 Northstar 虛構的職缺，因此不需要 API key、外部帳號、網路服務或模型回覆。([Python SDK 的 client 與 transport 說明](https://py.sdk.modelcontextprotocol.io/client/transports/)；[SDK `v2.3.0` 發布版本](https://github.com/modelcontextprotocol/python-sdk/releases/tag/v2.3.0)。)

先建立 Server，再放入一小組本機職缺資料：

```python
--8<-- "agent-notes/17-mcp-and-external-capabilities/example/mcp_job_demo.py:server-setup"
```

接著把一個函式登記為 tool。SDK 會讀取函式名稱、說明和參數型態，讓 MCP client 可以使用它：

```python
--8<-- "agent-notes/17-mcp-and-external-capabilities/example/mcp_job_demo.py:search-jobs"
```

然後 Client 啟動 Server 程序、查詢可用工具、呼叫 `search_jobs`，並印出文字結果：

```python
--8<-- "agent-notes/17-mcp-and-external-capabilities/example/mcp_job_demo.py:client-call"
```

把 [`mcp_job_demo.py`](example/mcp_job_demo.py) 和 [`requirements.txt`](example/requirements.txt) 存在同一個資料夾，就可以試跑完整程式。使用 Python `3.11` 或更新版本，安裝指定版本的 `mcp==2.3.0`，再從該資料夾執行 `python mcp_job_demo.py`。Client 會直接呼叫工具，印出兩筆虛構的台北職缺。[安裝與驗證說明](example/README.zh-TW.md)列出了預期輸出，可以對照檢查這次協定交換。

```python
--8<-- "agent-notes/17-mcp-and-external-capabilities/example/mcp_job_demo.py:complete"
```

本文依據 MCP 規格版本 `2026-07-28`。此版本的基礎協定使用無狀態、各自完整的請求，並在每個請求中協商能力。較舊的教學可能會展示早期版本的連線握手和 session ID；不要把這些舊版細節視為所有 MCP 版本的必要條件。([目前規格](https://modelcontextprotocol.io/specification/2026-07-28)；[版本更新說明](https://blog.modelcontextprotocol.io/posts/2026-07-28/)。)

我留下的簡單心智模型是：Host 決定 Agent 如何使用外部能力，MCP client 負責共用協定，server 把請求連到服務或資料。協定能讓這道邊界更容易重複使用；它不能保證結果正確、每個 Host 都支援相同功能，或某個操作一定安全。

## 參考資料

- Model Context Protocol，[規格 `2026-07-28`](https://modelcontextprotocol.io/specification/2026-07-28)，查閱日期：2026-12-02。
- Model Context Protocol，[Tools](https://modelcontextprotocol.io/specification/2026-07-28/server/tools)、[Resources](https://modelcontextprotocol.io/specification/2026-07-28/server/resources) 與 [Prompts](https://modelcontextprotocol.io/specification/2026-07-28/server/prompts)，查閱日期：2026-12-02。
- MCP Python SDK，[Client transports](https://py.sdk.modelcontextprotocol.io/client/transports/) 與[發布版本 `v2.3.0`](https://github.com/modelcontextprotocol/python-sdk/releases/tag/v2.3.0)，查閱日期：2026-12-02。
