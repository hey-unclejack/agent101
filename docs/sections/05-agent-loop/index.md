# Agent Loop

*Uncle Jack's Agent Notes · Updated 2026-11-30 · About 7 minutes*

<!-- lesson-layer: plain -->

## The useful part happens after the request

An Agent Loop is the repeated handoff between a model and the application around it. The model may ask for an operation; the application runs it and returns the result; then the model gets another chance to answer. The loop is the reusable control flow that connects those turns.

Take a familiar question: “Should I buy milk?” A model cannot see what is in a kitchen cupboard. It can ask the application to check the household inventory. The application looks up the item and returns “0 cartons left.” The next model response can use that observation to suggest adding milk to the shopping list.

That sounds like one small exchange, but the separation matters. A request is not the action. The model does not reach into the cupboard. The application decides how to handle a requested operation, performs it, and returns what happened. The model then receives that result as part of the conversation.

```mermaid
flowchart TB
    %% visual-id: agent-loop-cycle
    accTitle: How an application-executed Agent Loop repeats
    accDescr: The user asks a question and the model returns a response. The application checks whether that actual response contains a tool request. If yes, it calls the supplied tool executor, adds the result to the conversation, and checks whether the turn limit has been reached. If not, it asks the model again. If the response is a final answer, the application returns it and ends. If the limit is reached before a final answer, the run stops without one.
    start([User asks a question]) --> model[Application asks the model]
    model --> response{Did the response request a tool?}
    response -->|Yes| execute[Application calls the supplied tool executor]
    execute --> result[Add the tool result to the conversation]
    result --> limit{Has the turn limit been reached?}
    limit -->|No| model
    limit -->|Yes| stop([Stop without a final answer])
    response -->|No: final answer| finish[Application returns the final answer]
    finish --> done([Run ends])
```

Notice what the loop does and does not know. It can recognize that a response asks for a tool, pass that request to an executor, and carry the result forward. It does not need to know whether the tool checks a pantry, looks up a temperature, or reads a calendar. Those details belong to the application code plugged into the loop.

If the response is already a final answer, the application returns it right away. It does not have to run a tool for every question. The loop follows the response it receives.

The cycle is useful when new information can change the answer. If the model already has enough information, another round adds delay without value. And even when a tool returns something, the model might misunderstand it. A loop gives the answer another chance to use fresh information; it is not a guarantee of correctness.

There is another weak link: the result can be stale. Maybe someone bought milk after the household inventory was last updated. The application can return exactly what its record says, while the cupboard says something else. Asking the model again cannot fix that missing update. The loop carries information between steps; it does not make the source more reliable.

The same is true when a check fails. If the application cannot read the inventory, it should return a clear failure rather than an empty result that looks like “nothing left.” Otherwise, the next answer may sound certain even though the check never succeeded.

Some tools run in application code, as this example does. Other providers also offer tools that run on their own service, which follows a different execution path. The rest of this chapter focuses on the application-executed pattern; Chapter 6 examines tools more broadly.

<!-- lesson-layer: advanced -->

## Keep the cycle separate from the example

I used the loop shape in shareAI-lab's [`code.py`](https://github.com/shareAI-lab/learn-claude-code/blob/main/s01_agent_loop/code.py) as a reference: ask the model, handle a requested tool, return its result, then ask again. Its example is a live coding Agent with an Anthropic API connection and Bash execution. That is useful for showing a working system, but it mixes the loop with one provider protocol and one tool. Here, I want the loop itself to stay visible and replaceable.

The runnable example has two replaceable functions. `ask_model` supplies the next response; `execute_tool` carries out a requested operation. The loop accepts both as inputs. A **callback** is simply a function handed to another function so it can ask that function to do a particular job.

First, the loop asks for a response. A final response ends the run and returns its text:

```python
--8<-- "sections/05-agent-loop/example/agent_loop.py:loop-final"
```

Otherwise, the response must describe a tool request. The loop passes its name and arguments to the supplied executor. It never contains pantry-specific branching:

```python
--8<-- "sections/05-agent-loop/example/agent_loop.py:loop-dispatch"
```

After execution, the loop adds both the request and its result to the conversation. The next call to `ask_model` can now see what happened:

```python
--8<-- "sections/05-agent-loop/example/agent_loop.py:loop-feedback"
```

Those pieces form this complete, scenario-independent loop. It makes at most three model requests by default; if none returns a final answer, it raises a clear error instead of pretending the run finished normally.

```python
--8<-- "sections/05-agent-loop/example/agent_loop.py:agent-loop"
```

## A complete, local run

The full program connects that loop to a tiny pantry operation and a **scripted model**: fixed responses written in advance so the example behaves predictably. The demo response shape is a teaching protocol of our own, not an API format from any provider.

```python
--8<-- "sections/05-agent-loop/example/agent_loop.py:complete-example"
```

The test suite also gives the same loop a different executor, a pretend temperature lookup. The loop returns that result to the next model response, even though it has no idea what a pantry or temperature is. Other tests confirm that a loop which never receives a final response stops at its turn limit and that the pantry adapter refuses an unknown tool name.

Run the program with Python 3.10 or later. It uses only the standard library: no account, API key, package installation, or network access. From the [`example/`](example/README.md) directory, run `python3 agent_loop.py`; use `python3 -m unittest -v` to run the checks.

This verifies that our application-side loop and local operation work as written. It does **not** show an LLM deciding to call a tool, prove a real model will understand the returned result, or describe every provider's interface. OpenAI's [function-calling guide](https://developers.openai.com/api/docs/guides/function-calling) and Anthropic's [tool-use guide](https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools) document this application-executed handoff with their own provider-specific formats. Anthropic also describes [tools that run on its service](https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works).

The reusable idea is small: **the loop routes the conversation; the application supplies the model connection and the work that can be done.**

## References

- shareAI-lab, [`s01_agent_loop/README.zh.md`](https://github.com/shareAI-lab/learn-claude-code/blob/main/s01_agent_loop/README.zh.md) and [`code.py`](https://github.com/shareAI-lab/learn-claude-code/blob/main/s01_agent_loop/code.py), checked 2026-11-30.
- OpenAI, [Function calling](https://developers.openai.com/api/docs/guides/function-calling), checked 2026-11-30.
- Anthropic, [Define tools](https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools) and [How tool use works](https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works), checked 2026-11-30.
