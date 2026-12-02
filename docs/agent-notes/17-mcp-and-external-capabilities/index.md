# 17. MCP and External Capabilities

*Uncle Jack's Agent Notes · MCP Specification `2026-07-28` · Python SDK `2.3.0` · Sources checked 2026-12-02 · About 9 minutes*

MCP does not give an Agent a new brain. It gives an AI application a shared way to reach data and actions provided by other programs.

<!-- lesson-layer: plain -->

## Northstar needs to look outside the chat

In [Chapter 12](../12-skills-and-on-demand-knowledge/index.md), Northstar Books compared a saved listing with my preferences. Now I want the same assistant to find roles in Taipei. The listings might live in a job board, a company's hiring system, or a service that collects openings.

The AI application needs a way to ask that outside service for information and bring the answer back. Without a shared approach, every app and every service can end up needing its own custom connector. A connector is the piece that translates between two systems. Build enough one-off connectors and the same integration work gets repeated.

The **Model Context Protocol**, or **MCP**, defines a shared way for an AI application to exchange requests and results with a program that provides outside capabilities. Think of it like agreeing on a common plug shape: it makes connections easier to build, but it does not make every device compatible automatically. The application and the provider still need to support the same protocol and capabilities. ([MCP specification](https://modelcontextprotocol.io/specification/2026-07-28).)

## The server is a doorway to another system

In this arrangement, Northstar is the AI application. It connects to an MCP server that offers a job-search capability. The server may run on the same computer as Northstar or somewhere else. It handles the request using whatever data or service it is connected to, then returns the result.

The important point is the boundary: MCP describes how the application and server exchange information. It does not require a particular model, dictate how Northstar decides what to ask, or make the job listings accurate. It also does not automatically grant Northstar access to every service. The application still decides what to connect and what actions to allow.

That makes MCP useful when an AI application needs capabilities that live outside its own code. It is less useful when a task needs no external information or action. A shared connector shape reduces repeated integration work; it is not a guarantee that every application can use every server.

<!-- lesson-layer: advanced -->

## Follow one job search across the boundary

The current MCP specification describes three participants. The **host** is the AI application. Inside it, an **MCP client** speaks the protocol. An **MCP server** provides capabilities to that client. The server can then connect to another service or data source. ([MCP specification: overview](https://modelcontextprotocol.io/specification/2026-07-28).)

The sequence diagram below follows a request to find Taipei jobs. The model's internal reasoning is left out because MCP does not define how the host uses a model. The sample program later in this article replaces the real job service with fictional records stored locally in its server.

```mermaid
sequenceDiagram
    %% visual-id: mcp-job-search-request
    accTitle: A job search travels through an MCP client and server
    accDescr: The user asks an AI host to find Taipei job listings. The host passes the request to its MCP client. The client asks the MCP server to list tools and receives the available tools. It then calls the search_jobs tool. The server queries the job service and returns matching records to the client. The client returns the result to the host, which presents it to the user. The diagram does not show model reasoning or approval policy.
    actor User
    participant Host as AI application
    participant Client as MCP client
    participant Server as MCP server
    participant Jobs as Job-listing service
    User->>Host: Find Taipei job listings
    Host->>Client: Request a job search
    Client->>Server: List tools (tools/list)
    Server-->>Client: Available tools
    Client->>Server: Call search_jobs (tools/call)
    Server->>Jobs: Search for Taipei roles
    Jobs-->>Server: Matching listings
    Server-->>Client: Tool result
    Client-->>Host: Return the result
    Host-->>User: Present the listings
```

The messages `tools/list` and `tools/call` are two of the protocol's named operations. The first lets a client discover the tools a server currently makes available. The second asks the server to run one of them and return a result. In the local sample, the server handles the search itself using the small fixture; it does not contact a job board.

## Three kinds of capability

MCP servers can offer more than actions. The specification describes tools as functions a model can invoke, resources as data an application can use as context, and prompts as templates users can select. The protocol does not force every host to present them in the same way. ([Tools](https://modelcontextprotocol.io/specification/2026-07-28/server/tools); [resources](https://modelcontextprotocol.io/specification/2026-07-28/server/resources); [prompts](https://modelcontextprotocol.io/specification/2026-07-28/server/prompts).)

<!-- visual-id: mcp-server-capabilities -->
| Server capability | What it provides | Typical way it is used |
| --- | --- | --- |
| Tool | An operation, such as searching job listings | The model or host asks to run it |
| Resource | Data that can inform a response, such as a saved listing | The host chooses how to make it available as context |
| Prompt | A reusable message template, such as “compare this listing with my preferences” | The user selects or starts it through the host |

These descriptions are common interaction patterns, not an interface mandate. A host can decide how to show a resource or prompt. The current specification's security principles say a host must obtain the user's explicit consent before invoking a tool, but MCP itself cannot enforce that rule. Chapter 8 covers permission design; here, the key point is that a shared request format does not grant permission by itself. ([MCP specification: security and trust & safety](https://modelcontextprotocol.io/specification/2026-07-28#security-and-trust--safety).)

## A local exchange, without a live Agent

The code below uses the official MCP Python SDK `2.3.0`. One program runs in two modes: the client starts a copy of itself as a local server process, discovers `search_jobs`, calls it, and prints the returned listings. The fixture contains fictional Northstar roles, so this demonstrates the MCP exchange without an API key, external account, network service, or model response. ([Python SDK client and transports](https://py.sdk.modelcontextprotocol.io/client/transports/); [SDK `v2.3.0` release](https://github.com/modelcontextprotocol/python-sdk/releases/tag/v2.3.0).)

First the server is created with a small set of local listings:

```python
--8<-- "agent-notes/17-mcp-and-external-capabilities/example/mcp_job_demo.py:server-setup"
```

The next excerpt exposes a function as a tool. The SDK reads the function name, description, and argument type to make it available to an MCP client:

```python
--8<-- "agent-notes/17-mcp-and-external-capabilities/example/mcp_job_demo.py:search-jobs"
```

Then a client starts the server process, asks what tools it offers, calls `search_jobs`, and prints the text result:

```python
--8<-- "agent-notes/17-mcp-and-external-capabilities/example/mcp_job_demo.py:client-call"
```

To try the assembled program, save [`mcp_job_demo.py`](example/mcp_job_demo.py) and [`requirements.txt`](example/requirements.txt) in the same directory. Use Python `3.11` or later, install the pinned `mcp==2.3.0` dependency, then run `python mcp_job_demo.py` from that directory. The client calls the tool directly and prints two fictional Taipei listings. The [setup and verification instructions](example/README.md) show the expected output so you can check the protocol exchange.

```python
--8<-- "agent-notes/17-mcp-and-external-capabilities/example/mcp_job_demo.py:complete"
```

This article follows MCP specification revision `2026-07-28`, whose base protocol uses stateless, self-contained requests and per-request capability negotiation. Older tutorials may show a connection handshake and session ID from earlier revisions; those details should not be mistaken for requirements of every MCP version. ([Current specification](https://modelcontextprotocol.io/specification/2026-07-28); [revision release notes](https://blog.modelcontextprotocol.io/posts/2026-07-28/).)

The mental model I keep is simple: the host decides how its Agent uses outside capabilities, the MCP client speaks the shared protocol, and the server connects that request to its service or data. The protocol can make that boundary reusable. It cannot promise that the result is correct, that a host supports every feature, or that an operation is safe to run.

## References

- Model Context Protocol, [Specification `2026-07-28`](https://modelcontextprotocol.io/specification/2026-07-28), checked 2026-12-02.
- Model Context Protocol, [Tools](https://modelcontextprotocol.io/specification/2026-07-28/server/tools), [Resources](https://modelcontextprotocol.io/specification/2026-07-28/server/resources), and [Prompts](https://modelcontextprotocol.io/specification/2026-07-28/server/prompts), checked 2026-12-02.
- MCP Python SDK, [client transports](https://py.sdk.modelcontextprotocol.io/client/transports/), and [release `v2.3.0`](https://github.com/modelcontextprotocol/python-sdk/releases/tag/v2.3.0), checked 2026-12-02.
