# Skills and On-Demand Knowledge

*Uncle Jack's Agent Notes · Updated 2026-12-01 · About 7 minutes*

The same instructions do not need to be pasted into every request. A skill can keep a reusable procedure ready for the kind of task that needs it, while leaving unrelated work alone.

<!-- lesson-layer: plain -->

## One checklist, many job listings

Let's return to Northstar Books, our job-search assistant. I ask it to compare a saved listing with my preferences. The comparison should follow a familiar routine: check the location and schedule I said I prefer, compare required experience with what the listing says, and flag anything the listing does not tell us.

I could paste that checklist into every request. But if I ask Northstar to compare 10 listings, I would be repeating myself. I might also forget a step in one of the requests. It would be useful to keep the procedure somewhere the assistant can use when I ask for a job comparison.

That reusable procedure is a **skill**. A skill packages instructions for a kind of task and may include supporting material, such as a detailed reference. The important idea is not a special file name. It is that the procedure is available when relevant without making every conversation carry all of its details.

### A saved preference is not a procedure

Chapter 11 used memory to preserve a fact about me: perhaps I prefer daytime work. A skill answers a different question: how should Northstar compare a listing with the preferences it has been given?

And a skill is not the same as a tool. A job-search tool might retrieve a listing. The skill can tell Northstar what to check after the listing is available. The tool performs an operation; the skill guides a procedure using the operations the application already provides.

If Northstar has no way to retrieve listings, a skill cannot create one. If the application does not allow it to submit an application, adding a skill cannot grant that permission. A skill can guide work, but the surrounding application still determines what the Agent can do.

## Load the steps when the task calls for them

The [Agent Skills format](https://agentskills.io/home) describes **progressive disclosure**: a gradual loading pattern. A compatible client can make a short name and description available first. When the task seems to match, the Agent can read the full procedure. If it needs a detail that is kept separately, it can read that reference too.

Here is one illustrative path for Northstar. It shows a pattern supported by Agent Skills clients; it is not a promise that every product triggers or loads skills the same way.

<!-- visual-id: skill-on-demand-loading -->
```mermaid
sequenceDiagram
    %% visual-id: skill-on-demand-loading
    accTitle: A job-comparison skill loads only for a matching task
    accDescr: In one illustrative skill-compatible client, the user asks to compare a saved job listing. The client makes available skill descriptions, and the Agent judges whether the job-comparison skill fits. If it does, the Agent reads the main procedure and may read a separate comparison-criteria reference. It then returns a comparison. If the task does not match, it responds without loading this skill. The exact activation and loading behavior varies by client.
    actor User
    participant Client as Skill-compatible client
    participant Agent
    participant Folder as Skill folder
    User->>Client: Compare a saved job listing
    Client->>Agent: Task and available skill descriptions
    alt The Agent finds a match
        Agent->>Folder: Read SKILL.md
        Folder-->>Agent: Comparison procedure
        opt A detailed field definition is needed
            Agent->>Folder: Read comparison-criteria.md
            Folder-->>Agent: Field definitions
        end
        Agent->>Client: Return the comparison
        Client-->>User: Show the result
    else No skill matches
        Agent->>Client: Respond without this skill
        Client-->>User: Show the response
    end
```

The useful part is that the detailed checklist need not be loaded for every question. A request about bookstore opening hours does not need Northstar's job-comparison procedure. A request to compare a listing may.

This also has a limit: “available when relevant” does not mean “always chosen correctly.” A skill description that is vague may be missed or selected for the wrong task. And even a clear procedure cannot make an inaccurate listing accurate. The Agent still needs to distinguish stated facts from missing information.

<!-- lesson-layer: advanced -->

## What goes in a skill folder?

The open [Agent Skills specification](https://agentskills.io/specification) defines a skill as a folder with a required `SKILL.md`. That file has a short `name` and `description`, followed by instructions. Optional files can hold references, scripts, or other resources. The specification gives a shared shape for packaging skills; it does not make every client behave identically.

For Northstar, the small sample package has a `SKILL.md` describing when to compare a job listing and the steps to follow. A separate `comparison-criteria.md` lists the fields to check. The main file points to the reference so that its extra detail can be read when the comparison needs it. You can inspect the [sample skill instructions](example/compare-job-listing/SKILL.md), its [comparison criteria](example/compare-job-listing/references/comparison-criteria.md), and a note about [what this sample does and does not demonstrate](example/README.md).

The rendered instructions begin below the metadata. Open the [original SKILL.md](https://github.com/hey-unclejack/agent101/blob/main/docs/agent-notes/12-skills-and-on-demand-knowledge/example/compare-job-listing/SKILL.md) to see the `name` and `description` at the top of the file.

The package uses plain language. It says to use preferences the user has actually provided, label unknown details as unknown, and avoid guessing. It is an example of the file format and a proposed procedure—not a live run of a skill-compatible Agent.

## The folder is shared; the client behavior can differ

The standard describes the shape and a progressive way to reveal its contents. Products decide how skills are found, whether they can be called directly, which extra fields they support, and whether they can run bundled scripts. For example, OpenAI documents both direct invocation and automatic selection in ChatGPT and Codex; Claude Code documents its own invocation controls and extensions to the shared format. ([OpenAI, “Build skills”](https://developers.openai.com/codex/skills/); [Claude Code, “Skills”](https://code.claude.com/docs/en/skills), checked 2026-12-01.)

<!-- visual-id: skill-format-vs-client -->
| The shared package can provide | The client or application still decides |
|---|---|
| A name and description that help identify a task | Where skills are searched for and how they are selected |
| Instructions for a repeatable procedure | How the instructions enter the model's context |
| Optional references, assets, or scripts | Which tools are available and whether bundled code may run |

This is why “portable format” should not be read as “identical behavior everywhere.” Even a valid skill folder may need adjustment for a particular client. And writing a script into a skill does not, by itself, authorize the Agent to execute it. Those decisions belong to the environment that hosts the Agent.

## A useful skill starts with a real repeatable gap

It is tempting to turn every preference or instruction into its own file. I would first look for a repeated task where the assistant's steps are unclear or inconsistent. Then I would write only the procedure needed for that gap, keep details in a reference if they are not always needed, and try it on a few representative requests.

Anthropic's guidance on creating skills similarly recommends starting from observed task gaps and iterating with representative examples. That is practical author advice, not a guarantee that a skill will improve every model or task. ([Anthropic, “Equipping agents for the real world with Agent Skills,” published 2025-10-16; checked 2026-12-01](https://www.anthropic.com/research/equipping-agents-for-the-real-world-with-agent-skills).)

The distinction I keep is simple: **memory carries selected information forward; a skill carries a reusable procedure; a tool performs an operation.** The application decides how those pieces are made available and what the Agent is allowed to do.

## References

- Agent Skills, [Overview](https://agentskills.io/home) and [Specification](https://agentskills.io/specification), checked 2026-12-01.
- OpenAI, [Build skills](https://developers.openai.com/codex/skills/), checked 2026-12-01.
- Anthropic, [Claude Code Skills](https://code.claude.com/docs/en/skills), checked 2026-12-01.
- Anthropic, [“Equipping agents for the real world with Agent Skills”](https://www.anthropic.com/research/equipping-agents-for-the-real-world-with-agent-skills), published 2025-10-16; checked 2026-12-01.
