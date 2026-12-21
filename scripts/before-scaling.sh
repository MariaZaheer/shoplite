#!/usr/bin/env bash
# "Before scaling" test ke liye: HPA hatao aur har service ka 1 pod rakho.
set -euo pipefail
kubectl -n shoplite delete hpa --all
kubectl -n shoplite scale deployment/frontend deployment/product-service deployment/order-service --replicas=1
sleep 20
kubectl -n shoplite get pods
