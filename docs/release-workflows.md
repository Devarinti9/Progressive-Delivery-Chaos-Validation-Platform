# Release Workflows

## Canary path

```mermaid
flowchart LR
  CREATE[Create Release] --> W5[Route 5%]
  W5 --> A1[Analyze SLOs]
  A1 -->|pass| W20[Route 20%]
  A1 -->|fail| RB[Rollback]
  W20 --> A2[Analyze SLOs]
  A2 -->|pass| W50[Route 50%]
  A2 -->|fail| RB
  W50 --> A3[Analyze SLOs]
  A3 -->|pass| W100[Route 100%]
  A3 -->|fail| RB
  W100 --> A4[Final Analysis]
  A4 -->|pass| PROMOTE[Promote]
  A4 -->|fail| RB
```

## Analysis gates

Each analysis checks:

- success rate is greater than or equal to the configured minimum
- error rate is less than or equal to the configured maximum
- p95 latency is less than or equal to the configured threshold
- saturation is below 90%

A failed gate produces a `ROLLBACK` recommendation and resets canary traffic weight to zero in the quick-start API.

## Blue-green path

The API models blue-green releases as a strategy where an advance step moves the release to 100% traffic. The Kubernetes example keeps promotion manual and includes a pre-promotion analysis gate.
