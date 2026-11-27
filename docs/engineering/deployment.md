# Deployment | 部署與營運

Production deployment requires more than hosting an API endpoint. The system needs clear trust boundaries and operational controls.

## Deployment checklist

- [ ] Authenticate users and authorize every tool action.
- [ ] Apply least-privilege credentials and secret management.
- [ ] Validate tool arguments server-side.
- [ ] Set model, token, step, and time budgets.
- [ ] Add rate limits and concurrency controls.
- [ ] Use timeouts, retries, and idempotency keys appropriately.
- [ ] Require approval for consequential write actions.
- [ ] Store state durably where needed.
- [ ] Add tracing, metrics, alerts, and audit logs.
- [ ] Test failure, recovery, and rollback paths.
- [ ] Define data retention and deletion policies.

## Safe rollout

Start with offline evaluation, then a sandbox, then limited users or read-only operation. Expand permissions gradually as evidence supports it. Keep a clear kill switch and a human escalation path.
