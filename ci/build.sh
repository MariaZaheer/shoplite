#!/usr/bin/env bash
# Har microservice ke liye alag virtualenv, dependencies aur syntax check.
set -euo pipefail
for svc in product-service order-service frontend; do
  echo "=== Building $svc ==="
  python -m venv ".venvs/$svc"
  ".venvs/$svc/bin/pip" install --quiet --disable-pip-version-check \
      -r "services/$svc/requirements.txt" pytest==9.2.0
  ".venvs/$svc/bin/pip" check
  ".venvs/$svc/bin/python" -m compileall -q "services/$svc"
  echo "=== $svc build OK ==="
done
