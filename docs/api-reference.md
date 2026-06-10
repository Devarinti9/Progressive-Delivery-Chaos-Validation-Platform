# API Reference

## Authentication

Protected endpoints require one of the local demo bearer tokens documented in the main README. Production deployments should replace this mechanism with OIDC and centrally managed authorization.

## Core endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Liveness check |
| GET | `/metrics` | Prometheus-style event counters |
| GET | `/api/v1/me` | Return demo actor identity |
| POST | `/api/v1/releases` | Create a release record |
| GET | `/api/v1/releases` | List releases |
| GET | `/api/v1/releases/{id}` | Get release details |
| POST | `/api/v1/releases/{id}/advance` | Move to next canary stage |
| POST | `/api/v1/releases/{id}/analyze` | Evaluate SLO evidence |
| GET | `/api/v1/releases/{id}/analyses` | List analysis history |
| POST | `/api/v1/releases/{id}/promote` | Mark fully analyzed release as promoted |
| POST | `/api/v1/releases/{id}/rollback` | Manually roll back a release |
| POST | `/api/v1/chaos/experiments` | Schedule a chaos experiment |
| GET | `/api/v1/chaos/experiments` | List chaos experiments |
| POST | `/api/v1/chaos/experiments/{id}/start` | Mark experiment running |
| POST | `/api/v1/chaos/experiments/{id}/complete` | Record pass or fail result |
| GET | `/api/v1/audit-events` | Review platform audit trail |
| GET | `/api/v1/dashboard/summary` | Aggregate dashboard data |

## Example release request

```json
{
  "service_name": "checkout-api",
  "namespace": "payments",
  "version": "2.4.0",
  "previous_version": "2.3.7",
  "strategy": "canary",
  "max_error_rate": 0.02,
  "max_p95_latency_ms": 350,
  "min_success_rate": 0.98
}
```

## Example analysis request

```json
{
  "success_rate": 0.995,
  "error_rate": 0.005,
  "p95_latency_ms": 215,
  "saturation": 0.48
}
```
