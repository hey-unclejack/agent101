# Planning & Reasoning | 規劃與推理

Planning determines **what steps may achieve a goal**. Reasoning helps interpret context, compare options, and select the next action. These capabilities are model-dependent and should be supported by explicit system control.

## Common planning approaches

- **Direct response** — One model call, no external action.
- **Task decomposition** — Break a large goal into smaller subtasks.
- **Plan-and-execute** — Create a plan, then execute steps with checks.
- **Replanning** — Update the plan after new observations or failures.

## Practical pattern

1. Clarify the goal and constraints.
2. Identify required information and available tools.
3. Produce a short, verifiable plan.
4. Execute one bounded step.
5. Check the result against expected output.
6. Re-plan, finish, or request human input.

## Engineering safeguards

- Limit steps, retries, and execution time.
- Validate tool arguments outside the model.
- Do not treat model-generated reasoning as proof of correctness.
- Verify important results using independent checks where possible.
- Keep irreversible actions behind approval gates.

## Questions to investigate

- When does planning improve task success?
- How often should an agent re-plan?
- Can a simpler state machine achieve the same result?
