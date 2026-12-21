#!/usr/bin/env bash
# Jenkins user se chalao: sudo -u jenkins -H bash /tmp/start-minikube.sh
# --ports: app (30080), Prometheus (30090) aur Grafana (30300) EC2 ke public IP par khulte hain.
set -euo pipefail
cd ~
minikube start --driver=docker --cpus=2 --memory=4g --ports=30080:30080,30090:30090,30300:30300
minikube addons enable metrics-server
kubectl get nodes
