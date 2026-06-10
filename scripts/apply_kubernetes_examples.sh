#!/usr/bin/env bash
set -euo pipefail
kubectl apply -f infra/kubernetes/namespace.yaml
kubectl apply -f infra/kubernetes/network-policy.yaml
kubectl apply -f integrations/istio/services.yaml
kubectl apply -f integrations/istio/gateway.yaml
kubectl apply -f integrations/istio/virtual-service.yaml
kubectl apply -f integrations/argo-rollouts/analysis-template.yaml
kubectl apply -f integrations/argo-rollouts/rollout-canary.yaml
