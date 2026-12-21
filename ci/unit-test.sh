#!/usr/bin/env bash
# Teeno services ke tests chalao. Ek bhi fail ho to stage fail.
set -uo pipefail
root="$PWD"; mkdir -p reports/unit; failed=0
for svc in product-service order-service frontend; do
  echo "=== Unit tests: $svc ==="
  (cd "services/$svc" && "$root/.venvs/$svc/bin/python" -m pytest -v -p no:cacheprovider \
      --junitxml="$root/reports/unit/$svc.xml" -o junit_suite_name="$svc") || failed=1
done
exit $failed
