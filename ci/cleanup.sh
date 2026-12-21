#!/usr/bin/env bash
# Sirf is project ki cheezen delete hoti hain. "docker rm $(docker ps -aq)" mat likhna:
# minikube khud ek Docker container hai, woh bhi ur jayega.
set -uo pipefail
echo "=== Kubernetes resources ==="
kubectl -n shoplite delete hpa,deployment,service,pvc --all --ignore-not-found --timeout=120s
kubectl delete namespace shoplite monitoring --ignore-not-found --timeout=180s
kubectl delete pv shoplite-postgres-pv --ignore-not-found --timeout=60s
kubectl delete clusterrole,clusterrolebinding -l project=shoplite --ignore-not-found
minikube ssh -- sudo rm -rf /data/shoplite-postgres || true
echo "=== Docker containers aur images ==="
export DOCKERHUB_USER="${DOCKERHUB_USER:-x}" IMAGE_TAG="${IMAGE_TAG:-x}"
docker compose -p shoplite-test -f docker-compose.test.yml down -v --remove-orphans || true
docker ps -aq --filter label=project=shoplite | xargs -r docker rm -f
docker images -q --filter label=project=shoplite | sort -u | xargs -r docker rmi -f
echo "=== Baqi kya bacha ==="
kubectl get namespaces
kubectl get pv
docker ps
docker images
left=0
for ns in shoplite monitoring; do
  if kubectl get namespace "$ns" >/dev/null 2>&1; then echo "Namespace $ns abhi bhi mojood hai"; left=1; fi
done
exit $left
