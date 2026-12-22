#!/usr/bin/env bash
# Smoke-тесты k8s-стека. Запускать с хоста: bash k8s-docs/scripts/smoke.sh
set -euo pipefail
export PATH="$HOME/.local/bin:$PATH"
for kc in "$HOME/.kube/config" "$(dirname "$0")/../.kube/config" "./.kube/config"; do
  [ -f "$kc" ] && export KUBECONFIG="$kc" && break
done
fail=0
check() { if eval "$2" >/dev/null 2>&1; then echo "OK   $1"; else echo "FAIL $1"; fail=1; fi; }

check "pods all Ready"          "kubectl get pods -A --no-headers | grep -vE 'Running|Completed' | grep -v . || true; test -z \"\$(kubectl get pods -A --no-headers | grep -vE 'Running|Completed')\""
check "langchain /healthz"      "curl -sf -m 5 http://localhost/healthz -H 'Host: langchain.localhost'"
check "forgejo"                 "test \"\$(curl -s -m 5 -o /dev/null -w '%{http_code}' http://localhost/ -H 'Host: forgejo.localhost')\" = 200"
check "postgres pg_isready"     "kubectl exec -n postgres postgres-0 -- pg_isready -U app"
check "garage S3 endpoint"      "curl -s -m 5 http://localhost/ -H 'Host: s3.localhost' -o /dev/null"
exit $fail
