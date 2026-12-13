# Agent 101 | Uncle Jack's Agent Notes

[繁體中文](README.zh-TW.md)

Agent Notes is Agent 101's 20-chapter bilingual series on how AI agents work and how to build them. Start with a plain-language explanation, then follow the diagrams and runnable examples into the implementation. Many chapters include optional readings that trace a specific project, such as Pi, through versioned source code.

## Start reading

- [English · Chapter 1: What Is an Agent?](https://hey-unclejack.github.io/agent101/agent-notes/01-what-is-an-agent/)
- [Agent Notes outline and optional readings](docs/agent-notes/outline.md)
- [Skill Notes outline](docs/skill-notes/outline.md)

To try the code, start with [one model call](docs/agent-notes/05-making-a-model-call/example/README.md) or run the [local tool-use example](docs/agent-notes/07-tool-use/example/README.md) without a model or API key. The [capstone](docs/agent-notes/20-integrated-agent-capstone/index.md) brings the loop, a read-only search tool, and user approval together in a job-search Agent.

## Repository layout

| Path | Contents |
| --- | --- |
| [docs/agent-notes/](docs/agent-notes/) | English lessons, Traditional Chinese translations, and chapter-specific examples |
| [docs/skill-notes/](docs/skill-notes/) | Series outline and introduction to building Agent Skills |
| [mkdocs.yml](mkdocs.yml) | Site navigation and language configuration |

## Preview locally

Run these commands from the repository root.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
mkdocs serve
```

Open [the local site](http://127.0.0.1:8000/agent101/). Run a strict build to check the site.

```bash
mkdocs build --strict
```

## License

The original site tooling and runnable examples are available under the [MIT License](LICENSE). Copyright (c) 2026 heyunclejack.

Articles, translations, diagrams, and images are outside the MIT grant. When reusing or adapting third-party material, follow the source license and preserve any required attribution and notices. A reference link does not grant reuse rights.
