# 17.（選讀）Pi 如何把 MCP 工具接進 Agent

*Uncle Jack 的 Agent 筆記 · Pi `v1.7.0` · 原始碼查閱日期：2026-12-02 · 約 7 分鐘*

MCP server 可以描述一項工具，但這不代表 Agent 立刻就能使用。Pi 還需要一座橋：找出 MCP 工具、轉成 Pi 自己的工具介面，再把結果轉回來。

<!-- lesson-layer: plain -->

## 共用插頭，仍然需要轉接頭

上一章裡，Northstar Books 透過 MCP server 查詢職缺。現在假設 Northstar 是用 Pi 建立的。Server 提供 `search_jobs` 工具，但光是 server 宣告這項工具，Pi 的 Agent 還不能直接使用它。

兩邊的介面有關聯，但並不相同。MCP 說明 client 如何詢問 server 提供哪些工具，以及如何請 server 執行其中一項。Pi 的 Agent 則期待工具符合 Pi 自己的格式。Pi 必須把兩者接起來。

可以把它想成旅行用的轉接頭。牆上的插座有標準規格，但裝置仍需要適合自己插頭的轉接頭。這裡，Pi 的 `adapter`（轉接層）會讀取 MCP server 提供的工具說明，轉成 Agent 能使用的 Pi 工具。Agent 使用工具時，轉接層再透過 MCP 送出請求，並把回覆整理成 Pi 能接收的結果。

這條路徑有去有回：

1. Pi 連上設定好的 MCP server，詢問它提供哪些工具。
2. Pi 轉換找到的工具，讓自己的 Agent 可以呼叫。
3. 轉接層透過 server 執行呼叫，再把結果轉回來。

Northstar 求職搜尋只是用來追蹤流程的示意情境；它不是 Pi 內建功能，也不是實際的求職服務。

有一項細節屬於 Pi，而不是 MCP：Pi 自行決定如何把已發現的工具提供給 Agent 使用。本次查看的 Pi 版本預設使用 `codemode`：MCP 工具可經由 Pi 的 codemode 功能呼叫，而不是逐項直接列給模型。Pi 也支援 `direct` 設定，會把轉換後的工具逐項提供給模型。下方圖表刻意追蹤 `direct` 路徑，方便追蹤一次呼叫。MCP 本身沒有規定要採用哪一種方式。

<!-- lesson-layer: advanced -->

## 追蹤工具如何穿過 Pi 的邊界

我查閱了 Pi 官方發布版本 `v1.7.0` 的原始碼，版本標籤對應 commit [`fb0fe82`](https://github.com/earendil-works/pi/commit/fb0fe823539f6d04850f6e34748c01f01f212e1f)，查閱日期為 2026-12-02。三張短圖依序追蹤工具發現、註冊，再到後續的一次呼叫。呼叫流程假設 Pi 使用 `direct` 設定；該版本文件記載的預設值是 `codemode`。

<div class="agent101-wide-diagram" role="region" aria-label="可橫向捲動的圖表：MCP 工具發現流程" tabindex="0" markdown="1">

```mermaid
sequenceDiagram
    %% visual-id: pi-mcp-tool-discovery
    accTitle: Pi 如何找出 MCP server 提供的工具
    accDescr: Pi 的 MCP extension 使用 MCP client 連接 server，並詢問 server 提供的工具清單。Client 把找到的工具傳回 extension。下一張圖會顯示 Pi 如何轉換其中一項工具，讓 Agent 使用。
    participant Ext as Pi MCP extension
    participant Client as Pi MCP client
    participant Server as MCP server
    Ext->>Client: 連接
    Client->>Server: tools/list
    Server-->>Client: 工具清單
    Client-->>Ext: 已發現的工具
```
</div>
<p>在窄螢幕上可橫向捲動圖表，查看所有參與者。</p>

Extension 會把找到的工具說明交給 Pi 的工具轉接層，再由它轉成 Pi 工具定義，提供給 Agent。這就是共用 MCP 工具描述與 Pi 自有工具介面之間的接點。

<div class="agent101-wide-diagram" role="region" aria-label="可橫向捲動的圖表：Pi 工具註冊流程" tabindex="0" markdown="1">

```mermaid
sequenceDiagram
    %% visual-id: pi-mcp-tool-registration
    accTitle: Pi 如何轉換找到的工具並註冊給 Agent
    accDescr: Pi 的 extension 把 MCP 工具定義交給 Pi 工具轉接層。轉接層建立 Pi 工具定義並交還 extension，再由 extension 註冊給 Agent。最後一張圖呈現之後的工具呼叫。
    participant Ext as Pi MCP extension
    participant Adapter as Pi 工具轉接層
    participant Agent as Pi Agent
    Ext->>Adapter: 轉換工具說明
    Adapter-->>Ext: Pi 工具定義
    Ext->>Agent: 註冊工具
```
</div>
<p>在窄螢幕上可橫向捲動圖表，查看所有參與者。</p>

最後一張圖追蹤一次示意的 `search_jobs` 呼叫。固定版本的原始碼中，轉接層的執行函式會呼叫 MCP client，再把結果轉換回來。此呼叫流程假設使用 `direct` 暴露設定；Pi 文件記載的 `v1.7.0` 預設值是 `codemode`。

<div class="agent101-wide-diagram" role="region" aria-label="可橫向捲動的圖表：MCP 工具呼叫與結果" tabindex="0" markdown="1">

```mermaid
sequenceDiagram
    %% visual-id: pi-mcp-tool-return
    accTitle: Pi 如何傳送 MCP 工具呼叫並交還結果
    accDescr: Pi Agent 透過 Pi 工具轉接層呼叫已註冊的 search_jobs 工具。轉接層經由 MCP client 把參數傳給 server。結果再經 client 和轉接層傳回，由轉接層轉成 Pi 工具結果交給 Agent。
    participant Agent as Pi Agent
    participant Adapter as Pi 工具轉接層
    participant Client as Pi MCP client
    participant Server as MCP server
    Agent->>Adapter: search_jobs(arguments)
    Adapter->>Client: callTool(name, arguments)
    Client->>Server: tools/call
    Server-->>Client: 工具結果
    Client-->>Adapter: CallToolResult
    Adapter-->>Agent: Pi 工具結果
```
</div>
<p>在窄螢幕上可橫向捲動圖表，查看所有參與者。</p>

固定版本的原始碼把這些責任分在四個檔案中：

<!-- visual-id: pi-mcp-source-responsibilities -->
| Pi 原始碼 | 在這段流程中的工作 |
| --- | --- |
| [`runtime.ts`](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/packages/coding-agent/src/extensions/mcp/runtime.ts) | 連接 MCP server，找出它提供的工具 |
| [`index.ts`](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/packages/coding-agent/src/extensions/mcp/index.ts) | 協調 MCP extension 和工具註冊 |
| [`tools.ts`](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/packages/coding-agent/src/extensions/mcp/tools.ts) | 轉換工具定義、執行工具、轉換結果 |
| [`client.ts`](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/packages/mcp/src/client.ts) | 傳送 MCP `tools/list` 和 `tools/call` 操作 |

可以帶走的通用想法是「轉接層」，而不是 Pi 的 class 或函式名稱。Server 的工具定義和回覆屬於 MCP 一側；Agent 可呼叫的工具與工具結果屬於 Host 一側。轉接層負責轉換。Pi 自行選擇要如何把轉換後的工具提供給 Agent，所以 server 有某項工具，不足以說明模型實際看到它的方式。

## 版本界線要說清楚

這是特定 Pi 發布版本的案例，不代表 Pi 實作了所有 MCP 版本。Pi `v1.7.0` 在其[協定型別定義](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/packages/mcp/src/protocol/types.ts)與 MCP 套件[文件](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/packages/mcp/README.md)中，標示支援的協定版本為 `2025-11-25`。上一章則談到較新的 MCP 規格 `2026-07-28`。這裡追蹤的是 Pi 的轉接層，不能據此推論它相容於較新的規格版本。

本篇沒有安裝 Pi、呼叫模型、使用憑證或啟動 MCP server。這是一段有固定版本依據的原始碼導讀，`search_jobs` 仍然只是示意名稱。[Pi 的 MCP 指南](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/packages/coding-agent/docs/mcp.md)說明該版本的設定與工具暴露方式。

## 參考資料

- Pi，[發布版本 `v1.7.0`](https://github.com/earendil-works/pi/releases/tag/v1.7.0)，發布於 2026-11-27；原始碼 commit [`fb0fe823539f6d04850f6e34748c01f01f212e1f`](https://github.com/earendil-works/pi/commit/fb0fe823539f6d04850f6e34748c01f01f212e1f)，查閱日期：2026-12-02。
- Pi 原始碼：[`runtime.ts`](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/packages/coding-agent/src/extensions/mcp/runtime.ts)、[`index.ts`](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/packages/coding-agent/src/extensions/mcp/index.ts)、[`tools.ts`](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/packages/coding-agent/src/extensions/mcp/tools.ts) 與 [`client.ts`](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/packages/mcp/src/client.ts)，皆固定連到上述 commit。
- Pi，[MCP 指南](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/packages/coding-agent/docs/mcp.md)與 [MCP 協定型別定義](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/packages/mcp/src/protocol/types.ts)，皆固定連到同一 commit。
- Model Context Protocol，[規格 `2026-07-28`](https://modelcontextprotocol.io/specification/2026-07-28)，上一章討論的版本；查閱日期：2026-12-02。
