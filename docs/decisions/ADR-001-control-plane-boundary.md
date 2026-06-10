# ADR-001: Keep the control plane separate from cluster execution

## Status
Accepted

## Decision
Store release intent, evidence, experiment records, and audit history in the API while keeping Kubernetes execution assets declarative and external.

## Rationale
This prevents the quick-start service from embedding cluster-specific credentials and allows organizations to connect their preferred GitOps and approval workflows.
