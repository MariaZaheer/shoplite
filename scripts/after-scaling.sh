#!/usr/bin/env bash
# "After scaling" test ke liye: HPA wapas lagao.
set -euo pipefail
cd "$(dirname "$0")/.."
kubectl -n shoplite scale deployment/order-service --replicas=2
kubectl apply -f k8s/07-hpa.yaml
sleep 45
kubectl -n shoplite get hpa,pods
