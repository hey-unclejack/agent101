# Tool Use

*Uncle Jack's Agent Notes · Updated 2026-12-01 · About 7 minutes*

Last chapter's job-search assistant could look through a saved-job list. Now I
want to ask, “When does the Northstar Books role close?” A **tool** is a named
capability a model can request. In this chapter's example, the application
offers the task and runs its own code to do the work. Some providers also
offer hosted tools that they run on their own servers; those follow a related
request-and-result pattern, but do not use the same application-side handler.
([Anthropic, How tool use works](https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works), checked 2026-12-01.)

<!-- lesson-layer: plain -->

## The model asks; the application does the work

For the app-owned tools in this example, the application shows the model a
short menu with two options. It can search saved jobs, or check the deadline
for one saved job. The search result includes the job's location. The model
sees the person's question and the available tasks before requesting a task.

For the Northstar Books question, the model might ask the application to check
the deadline for “Customer Support Associate.” That request is not the lookup
itself. The application recognizes the task, runs its own search through the
saved list, and gives the result back to the model. The model can then answer
with the date.

This distinction is easy to miss: the model chooses and names a task; the
application supplies the actual work for an app-owned tool. A name with no
matching function is only a label. The model does not open the saved-job list
directly. With a hosted tool, the provider runs the operation instead; the
application may still choose which hosted capability to enable.

This helps when an answer depends on information held by an application, or
when the application needs a specific operation carried out. It is unnecessary
when the answer is already in the conversation. A tool also cannot make stale
data current or guarantee the model picked the right task. The application
decides what it offers and what each task can actually do.

Here is one request in that back-and-forth. The model asks the application to
check the saved job's deadline; the application looks it up and returns the
date before the model answers.

```mermaid
sequenceDiagram
    %% visual-id: tool-use-conversation
    accTitle: How the model asks the application to check a saved job
    accDescr: A person asks when the Northstar Books Customer Support Associate job closes. The application sends the question and available task descriptions to the model. The model asks to check the deadline for that job. The application finds its own deadline lookup, reads the saved record, returns the date to the model, and shows the answer to the person.
    actor Person
    participant App as Application
    participant Model as Model
    participant Jobs as Saved-job list
    Person->>App: Ask when the Northstar Books job closes
    App->>Model: Question and available task descriptions
    Model-->>App: Ask to check the Customer Support Associate deadline
    App->>App: Match request to an available task
    App->>Jobs: Look up the saved job's deadline
    Jobs-->>App: 2027-12-15
    App->>Model: Return the lookup result
    Model-->>App: Answer with the deadline
    App-->>Person: Show the answer
```

<!-- lesson-layer: advanced -->

## Add one task at a time

Chapter 6 already showed the model asking an application to search saved jobs,
then receiving the result. This chapter zooms in on how the application
describes available tasks and connects each task name to its own function.

The first task searches the fictional saved list. Its short description tells
the model what it is for; the Python function performs the local search:

```python
--8<-- "agent-notes/07-tool-use/example/tool_use.py:first-tool"
```

Now add a separate task to check one job's deadline. It has a different name
because it does a different job:

```python
--8<-- "agent-notes/07-tool-use/example/tool_use.py:second-tool"
```

The application needs a clear way to route each requested name to the right
function. This table connects the two names to the two functions. A **handler**
is simply the function that carries out one named task:

```python
--8<-- "agent-notes/07-tool-use/example/tool_use.py:dispatch"
```

The key idea from the reference chapter is the progression: add a named task,
connect it to a handler, then leave the loop alone. Its Bash and file tools are
useful for a coding agent. Here, searching a saved job and checking its
deadline make the same map easier to understand without shell commands or file
systems. ([shareAI-lab, `s02_tool_use`](https://github.com/shareAI-lab/learn-claude-code/tree/main/s02_tool_use),
checked 2026-12-01.)

For the app-owned tools here, the application owns both the task descriptions
and the code that runs each task. Some providers also offer hosted tools,
whose operation runs on the provider's servers. In either case, the model
receives a description and can request a task; the way the request and result
are represented depends on the provider. This local example uses a small,
provider-neutral Python representation. ([OpenAI Function calling](https://developers.openai.com/api/docs/guides/function-calling),
[Anthropic How tool use works](https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works),
checked 2026-12-01.)

## The complete small example

The full program keeps the two fictional job records, descriptions, functions,
and name-to-function table together. Prepared requests let the local code run
without a live model:

```python
--8<-- "agent-notes/07-tool-use/example/tool_use.py:complete-program"
```

Running the program shows the task descriptions and results from both
functions. The requests are fixtures, not replies from a model. The example
proves the application can route each known name and look up its local data; it
does not prove that a model would select the right task or write a correct
answer. It uses Python 3.10+ and the standard library, with no account, key,
network connection, or real job service. The [example README](example/README.md)
has the command, expected output, and tests.

Both operations only read fictional data. The assistant does not submit an
application or contact an employer. Chapter 8 covers permissions and
guardrails; Chapter 17 covers connecting external capabilities.

The takeaway is simple: **the model requests a named task; the application
connects that name to work it owns and returns what happened.**

## References

- Anthropic, [How tool use works](https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works), checked 2026-12-01.
- OpenAI, [Function calling](https://developers.openai.com/api/docs/guides/function-calling), checked 2026-12-01.
- shareAI-lab, [`s02_tool_use/README.zh.md`](https://github.com/shareAI-lab/learn-claude-code/blob/main/s02_tool_use/README.zh.md), checked 2026-12-01.
