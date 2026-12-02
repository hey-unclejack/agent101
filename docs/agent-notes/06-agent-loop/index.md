# Agent Loop

*Uncle Jack's Agent Notes · Updated 2026-12-02 · About 8 minutes to read, plus time to run the example*

A model can summarize a job posting in one response. But if I ask which job I saved, the answer lives in my application's saved list. The model cannot inspect that list by itself. The application has to let it request a lookup, run that lookup, and return the result.

In Chapter 5, I asked a model to summarize a fictional Customer Support Associate listing at Northstar Books. Now I want to know which company and location I saved. This small change—from information in the prompt to information held by the application—is where one model call becomes a loop.

<!-- lesson-layer: plain -->

## The model asks; the application checks

The application first sends my question to the model. The model may respond with a request to search the saved jobs. That request is not the search itself. It is more like asking someone to check a filing cabinet: the person asking has not opened the drawer yet.

The application runs the search and returns its result to the model. The model can then use that result in an answer. The cycle is simple: ask, do the requested work, return what happened, and let the model continue.

Sometimes the model can answer without asking for anything. Sometimes the search finds no matching job. In either case, the application needs a way to finish. It also needs a limit so a run cannot ask for more and more work forever.

This pattern helps when the answer depends on information the application holds, such as a saved-job list. It does not make old records current, guarantee that the model asks for the right lookup, or guarantee that it describes the result correctly. The application performs the search and controls when the run stops.

## One request, one handoff, one stopping rule

The first question separates an operation request from a response with no
operation. If there is no operation, the application either shows the final
text or reports that the model returned nothing. If there is an operation,
the application checks its request limit before running it.

```mermaid
flowchart TD
    %% visual-id: agent-loop-job-search
    accTitle: How the job-search loop continues or stops
    accDescr: A person asks about a saved job. The application asks the model for its next response. If the model requests an operation, the application checks whether the request limit has been reached. When another request is allowed, it searches the saved-job list, returns the result to the model, and asks for the next response. If the limit is reached, it reports that the run stopped without a final answer. If the model did not request an operation, the application shows its final text or reports an empty response.
    start([Person asks about a saved job]) --> ask[Ask the model for its next response]
    ask --> operation{Did the model request an operation?}
    operation -->|Yes| limit{Has the request limit been reached?}
    limit -->|No| search[Run the supported saved-job search]
    search --> result[Return the result to the model]
    result --> ask
    limit -->|Yes| stop[Report that the run stopped without an answer]
    operation -->|No| answer{Did the model return final text?}
    answer -->|Yes| show[Show the answer to the person]
    answer -->|No| empty[Report that the model returned no answer]
```

The main point is who does what: the model can request work, but the application runs it, sends back the result, and sets the stopping rule.

<!-- lesson-layer: advanced -->

## Keep the loop reusable

The loop should not need to know about job listings or a particular model provider. It accepts two functions: one asks the model for its next response, and one carries out a requested operation. A function passed to another part of a program so that it can call it later is often called a **callback**.

First, the example gives different model providers a small shared shape for a response and an operation request. The loop can use this shape without knowing the provider's field names:

```python
--8<-- "agent-notes/06-agent-loop/example/agent_loop.py:turn-types"
```

The loop asks for a response. A final answer ends the run. An operation request is passed to the supplied executor, and its result is sent along on the next model request. A request limit prevents an unfinished run from repeating without end:

```python
--8<-- "agent-notes/06-agent-loop/example/agent_loop.py:agent-loop"
```

The OpenAI adapter translates between this shared shape and the Responses API. For example, it reads the provider's function-call item and correlates the returned result with that request. Another provider may use different fields or a different conversation format. ([OpenAI Function calling](https://developers.openai.com/api/docs/guides/function-calling), [Responses API conversation state](https://developers.openai.com/api/docs/guides/conversation-state), checked 2026-12-01.)

```python
--8<-- "agent-notes/06-agent-loop/example/agent_loop.py:openai-adapter"
```

The application-side operation searches two fictional saved postings. It returns only the matching title, company, and location. It does not apply for a job or contact an employer:

```python
--8<-- "agent-notes/06-agent-loop/example/agent_loop.py:job-search-adapter"
```

Use the [setup and run instructions](example/README.md) with [`agent_loop.py`](example/agent_loop.py) and [`requirements.txt`](example/requirements.txt). The live example uses Python 3.10 or later, `openai==3.60.0`, network access, and `OPENAI_API_KEY`. A run may send several model requests and incur token charges. The offline tests use prepared responses to check the application's handoff. Whether a live model chooses the search or describes the fictional results correctly is a separate question.

??? note "Complete runnable program"

    ```python
    --8<-- "agent-notes/06-agent-loop/example/agent_loop.py:complete-program"
    ```

Chapter 7 adds more named operations and explains how an application connects each request to work it can perform. For a source-level look at Pi, continue with [Dissecting Pi's Agent Loop (optional reading)](advanced-pi-1-loop-boundary.md). The reusable idea here is smaller: **ask the model, carry out a requested operation in the application, return its result, then stop when the model answers or the request limit is reached.**

## References

- OpenAI, [Function calling](https://developers.openai.com/api/docs/guides/function-calling), checked 2026-12-01.
- OpenAI, [Conversation state](https://developers.openai.com/api/docs/guides/conversation-state), checked 2026-12-01.
- OpenAI, [GPT-5.4 mini model](https://developers.openai.com/api/docs/models/gpt-5.4-mini), checked 2026-12-01.
- OpenAI, [`openai-python` v3.60.0](https://github.com/openai/openai-python/releases/tag/v3.60.0), released 2026-11-26; checked 2026-12-01.
- Anthropic, [How tool use works](https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works), checked 2026-12-01.
