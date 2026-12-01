# 17. (Optional) How Pi Connects MCP Tools to Its Agent

*Uncle Jack's Agent Notes · Pi `v1.7.0` · source checked 2026-12-02 · about 7 minutes*

An MCP server can describe a tool, but that description is not automatically a tool the Agent can use. Pi needs a bridge: it discovers the MCP tool, adapts it to Pi's own tool interface, and translates the result back.

<!-- lesson-layer: plain -->

## A shared plug still needs an adapter

In the previous chapter, Northstar Books asked an MCP server for job listings. Now imagine Northstar is built on Pi. The server offers a `search_jobs` tool, but Pi's Agent cannot use that tool just because the server announced it.

The two sides speak related, but different, interfaces. MCP describes how a client can ask a server what tools it offers and request one of them. Pi's Agent expects tools in Pi's own format. Pi has to connect those pieces.

Think of a travel adapter. The wall outlet provides a standard shape, but a device still needs an adapter that fits its own plug. Here, Pi's `adapter` reads the tool description from the MCP server and makes a Pi-shaped version available to the Agent. When the Agent uses it, the adapter sends the request through MCP and reshapes the reply for Pi.

The path is two-way:

1. Pi connects to the configured MCP server and asks which tools it offers.
2. Pi adapts a discovered tool so its Agent can call it.
3. The adapter sends the call to the server and translates the result back.

The Northstar job search is only a way to follow that path. It is not a built-in Pi feature or a real job-search service.

One detail belongs to Pi rather than MCP: Pi decides how its Agent gets access to discovered tools. In the Pi release examined here, the default is `codemode`: MCP tools are available through Pi's codemode facility instead of each being declared directly to the model. Pi also supports `direct`, which declares the adapted tools to the model individually. The diagrams below follow that `direct` path to make one call easy to trace. MCP itself does not require either choice.

<!-- lesson-layer: advanced -->

## Following the tool across Pi's boundary

I traced the official Pi source at release `v1.7.0`, commit [`fb0fe82`](https://github.com/earendil-works/pi/commit/fb0fe823539f6d04850f6e34748c01f01f212e1f), checked 2026-12-02. The three short diagrams follow discovery, registration, then one later call. The call path assumes Pi's `direct` exposure option; Pi's documented default in this release is `codemode`.

<div class="agent101-wide-diagram" role="region" aria-label="Scrollable diagram: MCP tool discovery" tabindex="0" markdown="1">

```mermaid
sequenceDiagram
    %% visual-id: pi-mcp-tool-discovery
    accTitle: Pi discovers the tools offered by an MCP server
    accDescr: Pi's MCP extension uses its MCP client to connect to the server and request the server's tool list. The client returns the discovered tools to the extension. The next diagram shows how Pi adapts one of those tools for its Agent.
    participant Ext as Pi MCP extension
    participant Client as Pi MCP client
    participant Server as MCP server
    Ext->>Client: Connect
    Client->>Server: tools/list
    Server-->>Client: Tool list
    Client-->>Ext: Discovered tools
```
</div>
<p>On a narrow screen, scroll this diagram horizontally to inspect all participants.</p>

The extension passes the discovered description to Pi's tool adapter, which turns it into a Pi tool definition for the Agent. This is the seam between the shared MCP description and Pi's own tool interface.

<div class="agent101-wide-diagram" role="region" aria-label="Scrollable diagram: Pi tool registration" tabindex="0" markdown="1">

```mermaid
sequenceDiagram
    %% visual-id: pi-mcp-tool-registration
    accTitle: Pi adapts a discovered tool and registers it with the Agent
    accDescr: Pi's extension passes a discovered MCP tool definition to the Pi tool adapter. The adapter creates a Pi tool definition and returns it to the extension, which registers it with the Agent. The final diagram shows a later invocation.
    participant Ext as Pi MCP extension
    participant Adapter as Pi tool adapter
    participant Agent as Pi Agent
    Ext->>Adapter: Adapt tool description
    Adapter-->>Ext: Pi tool definition
    Ext->>Agent: Register tool
```
</div>
<p>On a narrow screen, scroll this diagram horizontally to inspect all participants.</p>

The final diagram follows one illustrative `search_jobs` call. In the pinned source, the adapter's execute handler calls the MCP client and converts the result. This call path assumes the `direct` exposure option; Pi's documented `v1.7.0` default is `codemode`.

<div class="agent101-wide-diagram" role="region" aria-label="Scrollable diagram: MCP tool call and result" tabindex="0" markdown="1">

```mermaid
sequenceDiagram
    %% visual-id: pi-mcp-tool-return
    accTitle: Pi sends an MCP tool call and returns its result
    accDescr: The Pi Agent calls the registered search_jobs tool through the Pi tool adapter. The adapter forwards the arguments through the MCP client to the server. The result travels back through the client and adapter, which converts it into a Pi tool result for the Agent.
    participant Agent as Pi Agent
    participant Adapter as Pi tool adapter
    participant Client as Pi MCP client
    participant Server as MCP server
    Agent->>Adapter: search_jobs(arguments)
    Adapter->>Client: callTool(name, arguments)
    Client->>Server: tools/call
    Server-->>Client: Result
    Client-->>Adapter: CallToolResult
    Adapter-->>Agent: Pi tool result
```
</div>
<p>On a narrow screen, scroll this diagram horizontally to inspect all participants.</p>

The pinned source separates these responsibilities across four files:

<!-- visual-id: pi-mcp-source-responsibilities -->
| Pi source | Responsibility in this trace |
| --- | --- |
| [`runtime.ts`](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/packages/coding-agent/src/extensions/mcp/runtime.ts) | Connects to an MCP server and discovers its tools |
| [`index.ts`](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/packages/coding-agent/src/extensions/mcp/index.ts) | Coordinates the MCP extension and tool registration |
| [`tools.ts`](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/packages/coding-agent/src/extensions/mcp/tools.ts) | Adapts a tool definition, runs it, and converts its result |
| [`client.ts`](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/packages/mcp/src/client.ts) | Sends the MCP `tools/list` and `tools/call` operations |

The reusable idea is the adapter boundary, not Pi's class or function names. A server's tool definition and result belong to the MCP side; the Agent's callable tool and result belong to the host side. The adapter translates between them. Pi chooses how to expose the adapted tool to its Agent, so a tool being available from a server does not, by itself, tell us how the model sees it.

## Keep the version boundary visible

This is a case study of a specific Pi release, not a claim that Pi implements every MCP revision. Pi `v1.7.0` advertises MCP protocol revision `2025-11-25` in its [protocol types](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/packages/mcp/src/protocol/types.ts) and MCP package [documentation](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/packages/mcp/README.md). The parent lesson discusses the later MCP specification revision `2026-07-28`. The source trace here explains Pi's adapter; it does not establish compatibility with that later revision.

No Pi installation, model request, credentials, or running MCP server is involved. The example is a reading of version-pinned source, and `search_jobs` remains illustrative. The [Pi MCP guide](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/packages/coding-agent/docs/mcp.md) documents the release's configuration and exposure choices.

## References

- Pi, [release `v1.7.0`](https://github.com/earendil-works/pi/releases/tag/v1.7.0), released 2026-11-27; source commit [`fb0fe823539f6d04850f6e34748c01f01f212e1f`](https://github.com/earendil-works/pi/commit/fb0fe823539f6d04850f6e34748c01f01f212e1f), checked 2026-12-02.
- Pi source: [`runtime.ts`](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/packages/coding-agent/src/extensions/mcp/runtime.ts), [`index.ts`](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/packages/coding-agent/src/extensions/mcp/index.ts), [`tools.ts`](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/packages/coding-agent/src/extensions/mcp/tools.ts), and [`client.ts`](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/packages/mcp/src/client.ts), all pinned to the source commit above.
- Pi, [MCP guide](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/packages/coding-agent/docs/mcp.md) and [MCP protocol types](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/packages/mcp/src/protocol/types.ts), pinned to the same commit.
- Model Context Protocol, [Specification `2026-07-28`](https://modelcontextprotocol.io/specification/2026-07-28), the revision discussed in the parent lesson; checked 2026-12-02.
