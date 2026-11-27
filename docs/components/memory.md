# Memory | 記憶

Memory gives an agent access to information beyond the immediate model input. It should be designed around a clear purpose, retention policy, and data boundary.

## Useful categories

| Type | Purpose | Example |
|---|---|---|
| Working state | Current task progress | Current step, pending actions |
| Conversation context | Recent interaction | User's latest requirements |
| Episodic memory | Past events or executions | What happened in a previous run |
| Semantic memory | Stable facts and knowledge | Product documentation, domain facts |
| Procedural memory | Reusable ways of working | A tested workflow or playbook |

These categories are conceptual; implementations may combine them.

## Common implementation choices

- Keep a compact state object for the active run.
- Store durable records in a database or document store.
- Use retrieval to bring relevant knowledge into context.
- Add timestamps, provenance, and confidence where useful.
- Provide mechanisms to correct, expire, or delete stored information.

## Risks and trade-offs

- Stale or incorrect memories can mislead future runs.
- Retrieval may return irrelevant or sensitive content.
- Long histories increase cost and context noise.
- Memory writes should be selective, not automatic by default.

## Design checklist

- What information is worth retaining?
- Who can read or modify it?
- How is freshness measured?
- How can a user inspect or correct it?
- What is the retention and deletion policy?
