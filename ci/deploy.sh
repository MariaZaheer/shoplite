#!/usr/bin/env bash
# YAML mein image ka naam/tag lagao, apply karo, aur har service verify karo.
set -euo pipefail
: "${DOCKERHUB_USER:?}" "${IMAGE_TAG:?}"
rm -rf build/k8s && mkdir -p build/k8s
for f in k8s/*.yaml; do
  sed -e "s|DOCKERHUB_USER/|${DOCKERHUB_USER}/|" -e "s|:IMAGE_TAG|:${IMAGE_TAG}|" "$f" > "build/k8s/$(basename "$f")"
done
kubectl apply -f build/k8s/00-namespace.yaml
kubectl apply -f build/k8s/01-secret.yaml -f build/k8s/02-storage.yaml -f build/k8s/03-postgres.yaml
kubectl -n shoplite rollout status deployment/postgres --timeout=300s
kubectl apply -f build/k8s/
for d in product-service order-service frontend; do
  if ! kubectl -n shoplite rollout status "deployment/$d" --timeout=300s; then
    kubectl -n shoplite get pods -o wide
    kubectl -n shoplite describe pods -l "app=$d" | tail -40
    kubectl -n shoplite logs -l "app=$d" --tail=40 || true
    exit 1
  fi
done
echo "=== Cluster status ==="
kubectl -n shoplite get deployments,pods,services,pvc,hpa
kubectl get pv
echo "=== Service checks ==="
url="http://$(minikube ip):30080"
for page in /health / /orders; do   # /orders tab hi 200 deta hai jab order-service aur database dono chalen
  curl -fsS --retry 10 --retry-delay 3 --retry-all-errors -o /dev/null -w "$page -> %{http_code}\n" "$url$page"
done
