# ShopLite

Small microservices shop used to demonstrate a CI/CD pipeline with Jenkins, Docker, Kubernetes (Minikube), Prometheus and Grafana.

| Service | Port | Job |
|---|---|---|
| frontend | 5000 | Web pages; calls the other two services |
| product-service | 5001 | Products and stock |
| order-service | 5002 | Orders; calls product-service to reserve stock |
| postgres | 5432 | Database |

## Folders

- `services/` – code, Dockerfile and unit tests of each microservice
- `tests/functional/` – Selenium tests
- `Jenkinsfile`, `ci/` – pipeline and its scripts
- `k8s/` – Deployments, Services, PV, PVC, HPA
- `monitoring/` – Prometheus, kube-state-metrics, Grafana and the dashboard
- `load/` – Locust workload
- `scripts/` – server setup, fault recovery and scaling demos

Set `DOCKERHUB_USER` in the `Jenkinsfile` before the first run. Passwords in `k8s/01-secret.yaml` are for this lab only.
