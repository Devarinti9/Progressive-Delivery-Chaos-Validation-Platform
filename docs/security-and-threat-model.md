# Security and Threat Model

## Protected assets

- release approvals and rollback actions
- environment-specific routing configuration
- observability evidence used for promotion decisions
- chaos-experiment targets
- platform audit history

## Key threats

| Threat | Impact | Mitigation direction |
|---|---|---|
| Unauthorized promotion | Risky version reaches production | Replace demo tokens with OIDC, least-privilege RBAC, and approval policy |
| Metrics manipulation | Incorrect promotion decision | Isolate monitoring plane, sign or validate evidence paths, audit queries |
| Chaos experiment misuse | Unplanned outage | Restrict experiment roles, namespace scope, duration, and allowed targets |
| GitOps drift | Live state diverges from approved configuration | Reconcile through GitOps controller and monitor drift |
| Sensitive audit leakage | Operational metadata exposure | Retention policy, access controls, redaction, and encrypted storage |

## Demo limitation

The bearer tokens in the repository are intentionally simple local credentials. They are not suitable for production use.
