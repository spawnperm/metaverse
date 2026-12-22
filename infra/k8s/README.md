# k8s-стек: манифесты

Деплой-артефакты k3d-кластера (namespace-ы `langchain`, `postgres`, `forgejo`):
Garage (S3), PostgreSQL 17, LangChain-сервис, Forgejo ( Helm), hardening
(NetworkPolicy default-deny + ServiceMonitor для Prometheus Operator),
CronJob бэкапов Postgres в Garage.

## Файлы
- `garage.yaml` — S3-совместимое хранилище Garage (StatefulSet 3 реплики, PVC garage-data).
- `postgres.yaml` — PostgreSQL 17 (StatefulSet, PVC postgres-data, initdb через Secret).
- `langchain.yaml` — FastAPI/langchain сервис с миграциями (initContainer) и /healthz.
- `forgejo-values.yaml` — Helm values для Forgejo.
- `hardening.yaml` — дефолт-дени NetworkPolicy по namespace + ServiceMonitor (под Grafana Alloy).
- `backup.yaml` — PVC postgres-backups + CronJob postgres-backup (pg_dumpall → PVC, ротация 7 дней).
- `smoke.sh` — smoke-тесты стека с хоста.

## Секреты
Все значения SECRET в манифестах — плейсхолдеры `CHANGE_ME__*`.
Реальные секреты создаются отдельно через `kubectl create secret` / sealed-secrets
и **никогда не коммитятся**. Имя secret'а и способ получения — только в документации.

## Порядок развёртывания
```bash
kubectl create namespace postgres langchain forgejo   # по одному на команду
kubectl apply -f postgres.yaml -n postgres
kubectl apply -f garage.yaml -n garage
kubectl apply -f forgejo-values.yaml ...              # helm upgrade --install
kubectl apply -f langchain.yaml -n langchain
kubectl apply -f hardening.yaml -f backup.yaml
bash smoke.sh
```

## Известные ограничения
- NetworkPolicy `allow-grafana-alloy` пока не включает скрейп метрик Garage (нужен
  ingress policy на 3903 для pod'ов с label app.kubernetes.io/name=garage).
- Garage 3 реплики требуют готовых PVC на каждого пода (local-path provisioner).
