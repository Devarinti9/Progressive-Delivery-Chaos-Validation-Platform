# ADR-002: Use explicit SLO gates before promotion

## Status
Accepted

## Decision
Require checks for success rate, error rate, p95 latency, and saturation before canary advancement or promotion.

## Rationale
Explicit gates are easier to explain, audit, and tune than an opaque release score. The platform can later add richer statistical analysis without removing the baseline controls.
