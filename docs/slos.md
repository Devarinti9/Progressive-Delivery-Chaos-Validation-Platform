# Service-Level Objectives

## Control-plane SLO examples

| Signal | Example target |
|---|---|
| API availability | 99.9% monthly |
| Release-record write latency | p95 below 500 ms |
| Audit-event persistence | 99.99% successful writes |
| Metrics scrape freshness | less than 60 seconds |

## Release-gate SLO examples

The demo defaults are:

- success rate at least 97%
- error rate no greater than 3%
- p95 latency no greater than 450 ms
- saturation below 90%

Service teams should override these thresholds based on their actual workloads and error budgets.
