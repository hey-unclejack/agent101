# Northstar Job-Comparison Skill (Illustrative)

This folder contains a small educational Agent Skill package. It is not a
runnable Agent, and this project does not provide a skill-compatible client or
a command that activates it. The files illustrate the open folder shape and a
plain-language procedure; they do not prove that a model will discover or
follow the skill.

## Get the sample files

Open the [example directory on GitHub](https://github.com/hey-unclejack/agent101/tree/main/docs/agent-notes/12-skills-and-on-demand-knowledge/example) for the original files, including the metadata at the top of `SKILL.md`. Keep the directory structure when copying them.

## Contents

- [`compare-job-listing/SKILL.md`](compare-job-listing/SKILL.md): task
  description and steps for comparing a listing.
- [`compare-job-listing/references/comparison-criteria.md`](compare-job-listing/references/comparison-criteria.md):
  fields to check when the procedure needs more detail.

The fictional Northstar assistant must already have the relevant listing and
the user's stated preferences available. The skill does not retrieve a listing,
read private memory, grant tool access, authorize an application, or call a
model. A real client may use different discovery, loading, invocation, or
resource-access behavior.
