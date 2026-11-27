# What is an AI Agent? | 什麼是 AI Agent？

## Short definition 簡短定義

An **AI agent** is a system that uses a model to interpret context, decide what to do, and take actions toward a goal — often by calling tools and observing the results.

AI Agent 是一種以目標為導向的系統：它接收資訊、判斷下一步、必要時呼叫工具，觀察結果後再繼續行動，直到完成任務、遇到限制或需要人類介入。

## Chatbot, assistant, agent

| System | Typical behavior | Autonomy |
|---|---|---|
| Chatbot | Responds to user messages | Low |
| AI assistant | Helps with information and tasks | Varies |
| Agent | Selects actions, observes outcomes, iterates toward a goal | Potentially higher |

These are useful distinctions, not strict industry-wide definitions. Products often combine all three.

## Core characteristics 核心特徵

1. **Goal-directed** — Has an objective or task to accomplish.
2. **Context-aware** — Uses instructions, conversation, state, and external information.
3. **Action-capable** — Can call tools or affect an external environment.
4. **Iterative** — Can observe results and choose a subsequent action.
5. **Bounded autonomy** — Operates within permissions, policies, and stopping conditions.

## A minimal agent loop

```text
Goal / User request
        |
        v
  Observe context
        |
        v
  Decide next action
        |
        v
  Act (tool / response)
        |
        v
  Observe result
        |
        +----> Continue / Re-plan
        |
        v
  Finish or ask for human input
```

## When is an agent useful?

Use an agent when a task requires flexible decisions across multiple steps, uncertain intermediate results, or tool selection. Prefer a deterministic script or workflow when the steps are known and stable.

## Important caveat

More autonomy does not automatically mean better performance. Agent loops introduce latency, cost, non-determinism, and new failure modes. Start with the smallest amount of autonomy that solves the problem.

## Further reading

- [Agent Architecture](architecture.md)
- [Agent vs Workflow](agent-vs-workflow.md)
