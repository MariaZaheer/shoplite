#!/usr/bin/env bash
# Ek frontend pod achanak band karo. Kubernetes naya pod banata hai aur app chalti rehti hai.
set -euo pipefail
here="$(dirname "$0")"; url="http://$(minikube ip):30080/"
echo "--- Pehle ---"; kubectl -n shoplite get pods -l app=frontend
bash "$here/availability-check.sh" "$url" 45 & checker=$!
sleep 5
victim=$(kubectl -n shoplite get pods -l app=frontend --field-selector=status.phase=Running -o jsonpath='{.items[0].metadata.name}')
echo "$(date +%T) killing pod: $victim"
kubectl -n shoplite delete pod "$victim" --grace-period=0 --force
sleep 2
echo "--- Kill ke foran baad ---"; kubectl -n shoplite get pods -l app=frontend
kubectl -n shoplite rollout status deployment/frontend --timeout=120s
echo "$(date +%T) recovery mukammal"
wait $checker
echo "--- Baad mein ---"; kubectl -n shoplite get pods -l app=frontend
kubectl -n shoplite get events --sort-by=.lastTimestamp | tail -8
