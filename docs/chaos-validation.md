# Chaos Validation

## Objective

Chaos validation checks whether a release can tolerate controlled failure before promotion. The API stores experiment records and audit events; the LitmusChaos manifests demonstrate Kubernetes fault injection.

## Included experiments

- pod deletion
- network latency injection
- dependency failure record type
- CPU stress record type

## Lifecycle

```mermaid
flowchart LR
  SCHEDULED --> RUNNING --> COMPLETED
  COMPLETED --> PASSED
  COMPLETED --> FAILED
```

## Kubernetes examples

- `integrations/litmus/pod-delete-chaosengine.yaml`
- `integrations/litmus/network-latency-chaosengine.yaml`

Before cluster use, verify namespace labels, service account permissions, target selectors, and experiment images against the installed LitmusChaos version.
