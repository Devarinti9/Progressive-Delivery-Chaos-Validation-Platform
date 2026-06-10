# Architecture

## Purpose

The platform separates **release intent** from **runtime delivery execution**. The FastAPI control plane stores rollout metadata, evidence, chaos-validation records, and audit events. Kubernetes-native assets demonstrate how an implementation can integrate with Argo Rollouts, Istio, Prometheus, and LitmusChaos.

## Component view

```mermaid
flowchart TB
  RE[Release Engineer] --> CP[Control Plane API]
  CP --> STORE[(Release and Audit Store)]
  CP --> PM[/Metrics Endpoint/]
  PM --> PROM[Prometheus]
  PROM --> GRAF[Grafana]
  CP -. desired release policy .-> AR[Argo Rollouts]
  AR --> VS[Istio VirtualService]
  AR --> AT[AnalysisTemplate]
  AT --> PROM
  CP -. validation request .-> LC[LitmusChaos]
  LC --> K8S[Kubernetes Workloads]
```

## Data model

- **Release**: service, namespace, versions, strategy, traffic weight, SLO thresholds, and release status.
- **AnalysisRun**: observed success rate, error rate, p95 latency, saturation, outcome, and recommended action.
- **ChaosExperiment**: target, fault type, duration, status, result, and notes.
- **AuditEvent**: actor, event type, target resource, and serialized details.

## Quick-start mode

SQLite is used by default so the platform can be run without infrastructure dependencies. Docker Compose switches the API to PostgreSQL and adds Prometheus and Grafana.

## Kubernetes integration boundary

The included manifests are declarative examples. They intentionally remain separate from the API database so an organization can connect the control plane to its own GitOps workflow, cluster credentials, approval controls, and environment topology.
