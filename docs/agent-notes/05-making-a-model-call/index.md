# Making a Model Call

*Uncle Jack's Agent Notes · Updated 2026-12-01 · About 6 minutes*

I am helping a friend review a fictional job posting. A model can turn its description
into a short, plain-language summary in one go. It does not need to look
anything up or take an action; it only needs the posting and a request to
summarize it. The text and instructions sent to the model are called a
**prompt**.

That small example helps me separate a model call from an Agent. The
application sends the model some text and gets generated text back. The person
or application still decides what to do with the reply.

```mermaid
sequenceDiagram
    %% visual-id: single-model-call-sequence
    accTitle: One request to a language model and one text response
    accDescr: A person asks an application to summarize a sample job posting. The application sends one text prompt to a hosted model service. The service returns generated text to the application, which shows it to the person for review. No tool is called and no application is submitted by the model.
    actor Person
    participant App as Application
    participant Model as Hosted model
    Person->>App: Ask for a plain-language job summary
    App->>Model: Send the prompt
    Model-->>App: Return generated text
    App-->>Person: Show summary for review
```

The application is doing the connecting. The model creates a response from
what the application sent; in this example, that is one job posting. I still
need to check whether the summary reflects the posting before I rely on it.

This is close to asking a question in a chat product, but here the request
comes from an application rather than a person typing into a chat window. The
application chooses what text to send and what to do with the returned text.
Because this program sends only one prompt, the model does not see a chat
history unless the application includes that history in the request.

A single call is useful for drafting, rewriting, or explaining text. By itself,
it does not search for other job postings, submit an application, or remember a
previous conversation that was not included. Those require more than asking
for one answer. **A model can summarize the posting; the application and
person decide what happens next.**

<!-- lesson-layer: plain -->

## One request, one response

In Chapter 4, I separated the model from the software that connects it to a
product. Here I’m looking at the smallest possible exchange: the application
sends one request to a model service, and the service returns text.

The technical name for that connection is an **API**: an agreed way for one
program to ask another service to do something. An **SDK** is a helper library
that makes a provider’s API easier to call from a program. Those names matter
when we write code, but the basic exchange is still the same: send the input,
receive the response.

<!-- lesson-layer: advanced -->

## Send a prompt to a real model

I’ll make the exchange real with OpenAI’s Python SDK and Responses API. This is
one provider’s implementation, not a universal way to call every model. The
current OpenAI quickstart uses `client.responses.create(...)` for a prompt and
exposes the returned text as `response.output_text`. I pinned the example to
the SDK and model versions listed below; check the linked documentation before
using a different version. [OpenAI's Python quickstart](https://developers.openai.com/api/docs/quickstart)

The first step is to send a model name and the prompt:

```python
--8<-- "agent-notes/05-making-a-model-call/example/call_model.py:model-request"
```

The SDK returns a response object. For this text-only call, the program reads
the generated text from it:

```python
--8<-- "agent-notes/05-making-a-model-call/example/call_model.py:read-output"
```

The full program connects these parts. `ask_model` keeps the request in one
function; `main` creates the client, calls it once, and prints the result.
The SDK reads `OPENAI_API_KEY` from the environment, so the key does not need
to appear in the source code. [OpenAI's key guidance](https://developers.openai.com/api/docs/guides/api-keys)

```python
--8<-- "agent-notes/05-making-a-model-call/example/call_model.py:complete-program"
```

The request uses the pinned model snapshot
`gpt-5.4-mini-2026-03-17`. Model availability can change; check the [model
page](https://developers.openai.com/api/docs/models/gpt-5.4-mini) before a live
run. API usage can incur token-based charges, so check the [current
pricing](https://developers.openai.com/api/docs/pricing) too. The example uses
synthetic text; do not send private job-search data unless you have permission
to share it with the service. A request can also fail if the key, network, or
model access is unavailable. This first program lets the SDK report such
errors; it does not add retries or recovery logic.

From the [`example/`](example/README.md) directory, follow the setup and run
steps in the README. A successful live run prints a short summary, though the
exact words may vary. The unit test in [`test_call_model.py`](example/test_call_model.py)
uses a fake client: it verifies which prompt and model the program sends and
that the returned text reaches the caller. It does not contact the API or prove
how a live model will answer.

This program makes one request and returns one response. It does not ask the
model to call a tool, repeat the exchange, or take action on the listing. The
next chapter adds a loop around model interactions; the following
chapter examines tool use in more detail.

## References

- OpenAI, [Developer quickstart](https://developers.openai.com/api/docs/quickstart), checked 2026-11-30.
- OpenAI, [Text generation](https://developers.openai.com/api/docs/guides/text?lang=python), checked 2026-11-30.
- OpenAI, [GPT-5.4 mini model](https://developers.openai.com/api/docs/models/gpt-5.4-mini), checked 2026-11-30.
- OpenAI, [API keys and service accounts](https://developers.openai.com/api/docs/guides/api-keys), checked 2026-11-30.
- OpenAI, [`openai-python` v3.60.0](https://github.com/openai/openai-python/releases/tag/v3.60.0), released 2026-11-26; checked 2026-11-30.
