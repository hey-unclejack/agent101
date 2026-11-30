# Agent Loop

*Uncle Jack's Agent Notes · Updated 2026-11-30 · About 8 minutes*

I can ask whether I need to buy milk, but a model cannot see what is in my
kitchen. The model can ask the application to check its record. The application
does the lookup, returns what it found, and the model can then finish its
answer.

That extra trip is the useful part of an **Agent Loop**: the application and
model take turns until the model has an answer or the application stops the
run. A model's request to do something is only a request. Python, or another
part of the application, must perform the actual work.

```mermaid
sequenceDiagram
    %% visual-id: agent-loop-handoff
    accTitle: The application returns a requested lookup to the model
    accDescr: A person asks the application whether to buy milk. The application sends an initial request to the model. If the model asks for a pantry lookup and the request limit allows another model request, the application reads its local record and sends the result back with a follow-up request. The exchange can repeat. If the model returns final text within the limit, the application shows it; if the limit is reached first, the application reports that no final answer was returned.
    actor Person
    participant App as Application
    participant Model as Model
    Person->>App: Ask whether to buy milk
    App->>Model: Send the question
    loop Tool requested and another request allowed
        Model-->>App: Request a pantry check
        App->>App: Read the local pantry record
        App->>Model: Send the result with a follow-up request
    end
    alt Final text before request limit
        Model-->>App: Return the final answer
        App-->>Person: Show the answer
    else Request limit reached first
        App-->>Person: Explain that no final answer was returned
    end
```

If the model already has enough information, the loop may finish without a
lookup. If it asks the application to check something, the answer can use the
result. The application supplies only the operations it is willing to run; the
model cannot reach into the kitchen by itself.

This helps when an answer depends on information outside the prompt, such as a
current record or a local file. It adds another model request and can add
delay or cost. A loop does not make the record accurate or guarantee that the
model interprets it correctly. If the information is already in the request,
one model call is usually enough.

<!-- lesson-layer: plain -->

## A request is not an action

In Chapter 5, one request produced one answer. A loop adds a handoff: the model
can return a structured **tool request**—a message asking the application to
run a named operation. The application decides whether it recognizes the
request, runs its own code, and sends the result back. The model can then
respond again.

The call-and-return pattern appears in provider APIs, though each provider has
its own message format. OpenAI describes a function call as a multi-step
exchange where the application runs the function and returns its result.
Anthropic documents the same client-executed pattern with different block
names. The shared idea is the handoff; the request fields are provider-specific.
[OpenAI Function calling](https://developers.openai.com/api/docs/guides/function-calling),
[Anthropic How tool use works](https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works)

<!-- lesson-layer: advanced -->

## Keep the loop separate from the pantry

The loop should not need to know what a pantry is—or which model provider is
connected. I use two callbacks, meaning functions passed in so the loop can
ask them to do a job: `ask_model` gets the next turn, and `execute_tool` runs
one requested operation. The loop receives a small, normalized description
of each model turn. Provider-specific identifiers stay in the adapter.

The first piece describes a requested operation and a model turn. `state` is
opaque to the loop: it carries whatever continuation marker the selected
provider needs, without teaching the loop that provider's format.

```python
--8<-- "sections/06-agent-loop/example/agent_loop.py:turn-types"
```

Next, the reusable core asks for a turn. If it contains a tool request, the
loop gives that request to the supplied executor and asks again with the
result. If there is final text, it returns it. A request limit prevents a
model that keeps asking for work from looping forever; reaching the limit
before a final answer raises an error instead of inventing one.

```python
--8<-- "sections/06-agent-loop/example/agent_loop.py:agent-loop"
```

## Connect one real model and one local operation

Chapter 5 introduced the OpenAI Python SDK and GPT-5.4 mini snapshot used here.
This is one provider adapter, not a universal model interface. The Responses API can
return an item whose type is `function_call`. That item describes a request;
it does not run the Python function. [OpenAI Function calling](https://developers.openai.com/api/docs/guides/function-calling)

On the first request, the adapter sends the task and one function description.
When a request comes back, it converts the provider item into the normalized
`ToolCall`. After Python runs the operation, the adapter sends the result in a
`function_call_output` item tied to its `call_id`, along with the prior
`response_id` as `previous_response_id`. Those fields belong to this API; other
providers use their own continuation and result formats. [Responses API
conversation state](https://developers.openai.com/api/docs/guides/conversation-state)

```python
--8<-- "sections/06-agent-loop/example/agent_loop.py:openai-adapter"
```

This example offers only a read-only pantry check. The executor accepts the
one known function name and reads a fixed in-memory record. It does not update
a shopping list or access a real pantry. The model's arguments are still
input, so the application checks the function name rather than dispatching
arbitrary names. Chapter 7 covers tool schemas, broader validation, side effects,
and permissions.

```python
--8<-- "sections/06-agent-loop/example/agent_loop.py:pantry-adapter"
```

Those parts form one runnable program. The adapter also sets
`parallel_tool_calls=False`, which tells this OpenAI API example to handle at
most one function request per model response. That keeps the handoff small;
multiple calls and their execution order belong to the next chapter. The
program allows up to three model requests. A loop can make several requests,
so check current model access and [API pricing](https://developers.openai.com/api/docs/pricing)
before running it. [GPT-5.4 mini model card](https://developers.openai.com/api/docs/models/gpt-5.4-mini)

```python
--8<-- "sections/06-agent-loop/example/agent_loop.py:complete-program"
```

The example uses Python 3.10 or later and `openai==3.60.0`. Follow the setup
and run steps in [the example README](example/README.md); the key belongs in
the `OPENAI_API_KEY` environment variable, not in the source. The unit tests
use prepared model responses, so they verify the application handoff without
making API calls or incurring charges. They cannot prove that a live model
will request the tool or give a correct final answer. [OpenAI Python SDK
v3.60.0](https://github.com/openai/openai-python/releases/tag/v3.60.0),
checked 2026-11-30.

I used the loop shape in shareAI-lab's [Agent Loop example](https://github.com/shareAI-lab/learn-claude-code/blob/main/s01_agent_loop/code.py)
as a reference: ask the model, handle a tool request, return the result, and
ask again. That runnable coding-agent example connects the loop to a specific
provider and Bash. Here the loop core, provider adapter, and local operation
are separate so the example can show which parts of the cycle are reusable.
Source checked 2026-11-30.

The reusable idea is simple: **the model can request work, but the application
runs it, returns what happened, and decides when to stop.**

## References

- OpenAI, [Function calling](https://developers.openai.com/api/docs/guides/function-calling), checked 2026-11-30.
- OpenAI, [Conversation state](https://developers.openai.com/api/docs/guides/conversation-state), checked 2026-11-30.
- OpenAI, [GPT-5.4 mini model](https://developers.openai.com/api/docs/models/gpt-5.4-mini), checked 2026-11-30.
- OpenAI, [`openai-python` v3.60.0](https://github.com/openai/openai-python/releases/tag/v3.60.0), released 2026-11-26; checked 2026-11-30.
- Anthropic, [How tool use works](https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works), checked 2026-11-30.
- shareAI-lab, [`s01_agent_loop/code.py`](https://github.com/shareAI-lab/learn-claude-code/blob/main/s01_agent_loop/code.py), checked 2026-11-30.
