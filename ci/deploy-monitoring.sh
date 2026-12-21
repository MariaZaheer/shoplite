#!/usr/bin/env bash
set -euo pipefail
: "${GRAFANA_PASSWORD:?}"
kubectl apply -f monitoring/01-prometheus.yaml -f monitoring/02-kube-state-metrics.yaml
kubectl -n monitoring create configmap grafana-dashboards --from-file=monitoring/dashboard.json \
  --dry-run=client -o yaml | kubectl apply -f -
kubectl -n monitoring create secret generic grafana-admin --from-literal=password="$GRAFANA_PASSWORD" \
  --dry-run=client -o yaml | kubectl apply -f -
kubectl apply -f monitoring/03-grafana.yaml
for d in prometheus kube-state-metrics grafana; do
  kubectl -n monitoring rollout status "deployment/$d" --timeout=300s
done
kubectl -n monitoring get pods,services
echo "=== Prometheus targets ==="
sleep 25
curl -fsS "http://$(minikube ip):30090/api/v1/targets?state=active" | python3 -c '
import json, sys
for t in json.load(sys.stdin)["data"]["activeTargets"]:
    print(t["health"], t["labels"]["job"], t["scrapeUrl"], t["lastError"])'
