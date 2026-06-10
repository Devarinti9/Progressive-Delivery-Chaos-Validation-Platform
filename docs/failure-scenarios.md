# Failure Scenarios

## SLO regression during canary

Expected behavior: analysis returns `FAILED`, recommendation becomes `ROLLBACK`, and canary weight resets to zero.

## Monitoring backend unavailable

Expected enterprise behavior: pause promotion and fail closed. The local API accepts supplied metrics only to make the workflow easy to test.

## Istio routing drift

Expected enterprise behavior: detect drift through GitOps reconciliation and stop rollout advancement until desired and live states converge.

## Chaos experiment exceeds intended blast radius

Expected enterprise behavior: restrict namespaces, service accounts, selectors, and durations; require explicit approval for higher-risk experiments.

## Database outage

Expected behavior: release writes fail and promotion activity should stop until persistence is restored.
