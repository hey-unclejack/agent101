---
name: issue-brief
description: Prepare a three-line internal report from a customer issue. Use for engineering handoffs and bug reports.
---

# Prepare an issue brief

Use the customer's observations. Keep guesses about causes separate.
Return three lines in order. Write "Not stated" if a field has no evidence.

1. Action — What the customer did.
2. Observed result — What failed. Preserve any successful comparison here.
3. Environment — Tag each detail and keep only roles listed in the
   [environment rule](references/environment.json), in order of mention.

Use `failed` for details specific to a failed attempt, `worked` for those
specific to a successful one, `shared` for conditions across attempts, and
`guess` for proposed alternatives without evidence of use. If a detail was
present throughout, use `shared`. Ask for clarification if the evidence
cannot be classified.
