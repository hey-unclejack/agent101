# Human-in-the-Loop | 人類介入模式

Human-in-the-loop (HITL) keeps people involved at important decision points: clarification, review, approval, exception handling, or final sign-off.

## Common checkpoints

- **Clarification** — Ask for missing requirements.
- **Review** — Present a draft or proposed plan.
- **Approval** — Require confirmation before a consequential action.
- **Escalation** — Hand off when confidence is low or policy is unclear.
- **Correction** — Let a person revise the agent's assumptions or output.

## Good approval design

Show the proposed action, target, relevant data, expected consequence, and any irreversible effects. Approval should be specific to the action being approved, expire when the underlying proposal changes, and be recorded for audit.

Do not use a generic “Are you sure?” prompt when the user cannot see what they are approving.
