# Advanced: How Pi Loads Skills on Demand (Optional)

*Uncle Jack's Agent Notes · Updated 2026-12-02 · About 6 minutes*

Pi does not need to put every skill's full instructions in front of the model at the start. Its implementation first makes a short skill listing available, then follows one of two paths to load the full instructions. The split is useful: Pi can prepare the files, but the model still decides whether a description fits the current task.

<!-- lesson-layer: plain -->

## Finding a skill is not the same as using it

In Chapter 12, Northstar Books had a `compare-job-listing` skill: a reusable procedure for comparing a job posting with preferences the user had already supplied. Imagine that same skill is available to Pi.

When Pi starts, it looks for skills in its configured locations. It gives the model a short entry for each available skill: its name, description, and file location. It does not put the full procedure into the conversation at this point. Pi describes this as a way to keep detailed instructions out of the model's context until they are needed. ([Pi Skills documentation, `v1.7.0`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/skills.md), checked 2026-12-02.)

If the user asks Northstar to compare a job posting, the model can notice that the skill's description fits and read the procedure. If the user asks about bookstore opening hours, that same procedure may be irrelevant and remain unread. The word “can” matters: Pi supplies the description and a way to read the file, but the model chooses whether to use it. Pi's documentation warns that a model may fail to load a relevant skill.

There is also a direct way to request a skill by name. That route does not wait for the model to decide whether the description matches. The details are useful for understanding Pi, but they are not part of the Agent Skills format every client must follow.

If a task depends on following a particular checklist, relying on automatic selection may be a poor fit. Direct invocation removes the selection step, though the model can still misunderstand or skip an instruction.

The distinction to keep is simple: **Pi can discover a skill deterministically; model-selected use is not guaranteed.**

<!-- lesson-layer: advanced -->

## Trace one skill through Pi `v1.7.0`

I followed the official Pi source at release tag `v1.7.0`, checked on 2026-12-02. A skill moves through three different parts of the client. They do different jobs; there is no single “load skill” step that both finds the file and decides to use it.

### 1. The resource loader finds files and reads metadata

Pi's [`loadSkillsFromDir`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/skills.ts#L168-L286) searches a configured directory for skill files. When a directory contains `SKILL.md`, Pi treats it as the skill's root; otherwise, it can search into subdirectories. Pi's [`loadSkills`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/skills.ts#L414-L505) combines skills from the applicable locations and explicit paths.

For each file it accepts, Pi parses the frontmatter and keeps the name, description, and file path as skill metadata. This is still discovery. The body of `SKILL.md` has not yet been included in the prompt just because the file was found.

### 2. The prompt builder gives the model a short index

Pi's [`formatSkillsForPrompt`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/skills.ts#L358-L386) turns the visible entries into an `<available_skills>` section. Each entry includes a name, a description, and a location. It also tells the model which existing reader it can use to load a matching skill.

The [`system-prompt.ts` builder](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/system-prompt.ts#L170-L182) adds that section only when Pi has a file-reading route available. So the short listing is not just a list for the user interface. It is information supplied to the model along with the task.

For Northstar, the listing can say, in effect: “`compare-job-listing` helps compare postings; its instructions are at this path.” The detailed criteria stay in the file until the model or user asks Pi to load them.

### 3. Automatic and direct activation take different paths

In the automatic path, the model sees a task and the short skill index. If it judges a description relevant, Pi directs it to use an available reader, such as `read`, to open `SKILL.md`. That read returns the full procedure into the model's context. The model may then read a linked reference file if the instructions call for it. Pi provides the mechanism, but the model's choice is a judgment—not a fixed rule in the loader.

In the direct path, a user can invoke `/skill:compare-job-listing` and add a request. Pi's [`_expandSkillCommand`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/agent-session.ts#L2309-L2338) reads the skill file, removes its frontmatter, and expands the skill content with the user's request before processing it. This is how Pi makes direct invocation more predictable. It still does not guarantee that the model follows every instruction in the file.

```mermaid
sequenceDiagram
    %% visual-id: pi-skill-loading-path
    accTitle: Two ways Pi loads a skill
    accDescr: In Pi's automatic path, Pi gives the model a task and a short skill listing; the model may decide that the skill fits and use an existing reader to load SKILL.md. It may also continue without loading it. In the separate direct path, the user invokes the named skill and Pi's session handler reads the file and expands it with the request before sending it to the model. In both paths the model returns its response to Pi, which delivers it to the user. The two paths do not guarantee the model will follow every instruction.
    actor User
    participant Pi
    participant Model
    participant File as SKILL.md
    alt Automatic selection
        User->>Pi: Compare a job posting
        Pi->>Model: Task + skill index
        alt Model judges the skill relevant
            Model->>Pi: read SKILL.md
            Pi->>File: Open file
            File-->>Pi: Instructions
            Pi-->>Model: Instructions
            Model-->>Pi: Response
        else Model does not select this skill
            Model-->>Pi: Response without skill
        end
    else Direct invocation
        User->>Pi: /skill:compare-job-listing + request
        Pi->>File: Read and expand command
        File-->>Pi: Instructions
        Pi->>Model: Instructions + request
        Model-->>Pi: Response
    end
    Pi-->>User: Deliver response
```

The diagram's important boundary is between **Pi's file handling** and **the model's selection**. Pi can scan and prepare a skill entry. In the automatic path, the model chooses whether to read it. In the direct path, the session handler loads it because the user named it.

Pi also supports a `disable-model-invocation` setting that omits a skill from the automatic listing while leaving it available for explicit invocation. This is one of Pi's implementation details, not a portable permission control or a universal field behavior. See the [versioned skill documentation](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/skills.md#understand-how-skills-load).

## What this case study does—and does not—show

Pi gives a concrete shape to the progressive-disclosure idea from Chapter 12: expose a small index first, then load detailed guidance when a task calls for it. Its directory search, XML-like prompt section, `read` guidance, and slash command are Pi's choices. They do not define how other Agent Skills clients must work.

And loading is not obeying. A skill can tell an Agent how to perform a procedure, but it does not create a missing tool or guarantee that the model will apply every step. That is why I separate three claims: **Pi found the file; the skill became available to the model; the model actually used it.** Only the first two are directly controlled by the client in the automatic path.

## References

- Pi, [Skills documentation at `v1.7.0`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/skills.md), checked 2026-12-02.
- Pi, [`skills.ts` at `v1.7.0`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/skills.ts), especially `loadSkillsFromDir`, `loadSkills`, and `formatSkillsForPrompt`; checked 2026-12-02.
- Pi, [`system-prompt.ts` at `v1.7.0`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/system-prompt.ts), skill-section assembly; checked 2026-12-02.
- Pi, [`agent-session.ts` at `v1.7.0`](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/agent-session.ts), `_expandSkillCommand`; checked 2026-12-02.
