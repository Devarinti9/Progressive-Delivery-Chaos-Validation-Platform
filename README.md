# Progressive Delivery and Chaos Validation Platform

Corporate-style release-engineering control plane for policy-gated canary deployments, SLO analysis, automated rollback, chaos validation, auditability, and Kubernetes progressive-delivery integration.

## Why this exists

Large engineering organizations need safer release workflows than a single all-at-once deployment. This repository models a platform that lets release engineers create rollout records, advance canary traffic in controlled stages, evaluate SLO evidence, trigger rollback when thresholds fail, and schedule chaos experiments before promotion.

The runnable API uses SQLite by default for fast evaluation in GitHub Codespaces. The repository also includes integration-ready Kubernetes assets for Argo Rollouts, Istio, LitmusChaos, Helm, Prometheus, and Grafana.

## Capabilities

- Release catalog with canary and blue-green strategies
- Controlled traffic stages: 5%, 20%, 50%, and 100%
- SLO analysis for success rate, error rate, p95 latency, and saturation
- Automatic rollback when analysis thresholds fail
- Manual promotion and rollback workflows
- Chaos experiment scheduling and completion records
- RBAC-style demo bearer tokens
- Audit trail and Prometheus-style metrics
- Docker Compose with PostgreSQL, Prometheus, and Grafana
- Argo Rollouts, Istio, and LitmusChaos example manifests
- Helm chart for the platform API
- GitHub Actions CI and automated tests
- Runbooks, threat model, SLOs, failure scenarios, ADRs, changelog, and roadmap

## Architecture

```mermaid
flowchart LR
    USER[Release Engineer] --> API[FastAPI Control Plane]
    API --> DB[(SQLite or PostgreSQL)]
    API --> METRICS[/Prometheus Metrics/]
    METRICS --> PROM[Prometheus]
    PROM --> GRAF[Grafana]
    API -. integration artifacts .-> ROLLOUTS[Argo Rollouts]
    ROLLOUTS --> ISTIO[Istio Traffic Routing]
    ROLLOUTS --> ANALYSIS[Prometheus AnalysisTemplate]
    API -. scheduled validation .-> LITMUS[LitmusChaos]
```

## Quick start in GitHub Codespaces

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
cp .env.example .env
python scripts/seed_demo.py
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Open the forwarded port and visit `/docs`.

## Demo tokens

| Role | Bearer token |
|---|---|
| Admin | `admin-demo-token` |
| Release engineer | `release-demo-token` |
| Viewer | `viewer-demo-token` |

These are local demo tokens only. Replace them with enterprise OIDC in a real deployment.

## Useful commands

```bash
python -m pytest -q
bash scripts/demo_requests.sh
docker compose up --build -d
```

## Repository layout

```text
app/                    Runnable control-plane API
integrations/           Argo Rollouts, Istio, and Litmus examples
infra/                   Kubernetes and Prometheus assets
helm/                    Platform API Helm chart
ops/                     Grafana provisioning and dashboard
scripts/                 Demo and deployment helpers
tests/                   Automated API tests
docs/                    Architecture, security, SLOs, runbooks, ADRs
```

## Honest scope

The API is designed to run immediately in Codespaces. The Kubernetes manifests are integration-ready examples and require a cluster with Argo Rollouts, Istio, LitmusChaos, and monitoring components installed before use.

## Detailed documentation

Start with [`docs/README.md`](docs/README.md).
