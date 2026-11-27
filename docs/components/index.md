# Core Components | 核心元件

Agent 系統通常由多個可獨立設計與測試的元件組成。

- [Planning & Reasoning](planning-reasoning.md) — 任務拆解、決策與重新規劃。
- [Memory](memory.md) — 工作狀態、短期上下文與長期記憶。
- [Tools](tools.md) — Function calling、API、檔案與外部系統。

## Component design checklist

- Inputs and outputs are explicit.
- Failures and timeouts are handled.
- Permissions follow least privilege.
- State ownership and persistence are clear.
- Each component can be tested independently.
