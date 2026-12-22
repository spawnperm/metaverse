# План улучшений k8s-стекa (эволюционные итерации)

Статус: в работе. Принципы: DDD, Document-first, обратимые итерации, docs-as-code.

## Аудит (iter 0)
- Секреты в открытом виде в *.yaml и stack-credentials.txt (риск).
- Нет NetworkPolicy: любой под может ходить куда угодно.
- Нет securityContext (runAsNonRoot, readOnlyRootFilesystem).
- Garage admin API (3903) торчит в Ingress без ограничений.
- Пробы и лимиты ресурсов — есть (хорошо).
- Мониторинг: metrics-server есть, алертов/дашбордов нет.

## Итерация 1 — Безопасность + Инфраструктура
1. NetworkPolicy: default-deny в namespace + явные разрешения (traefik→сервисы, langchain→postgres/garage).
2. securityContext: runAsNonRoot, drop capabilities, readOnlyRootFilesystem где возможно.
3. Убрать admin-Ingress garage либо закрыть IP-allowlist.

## Итерация 2 — Документация + CI/CD
- README, ADR (выбор garage, postgres, traefik), инструкция восстановления.
- Smoke-скрипт проверки стека (healthz, s3 put/get, psql ping).

## Итерация 3 — Производительность + DevOps
- requests/limits по метрикам, PDB для StatefulSet, бэкапы garage/postgres в S3 (CronJob).

## Итерация 1 — Безопасность + Инфраструктура (2026-12-23)
### Найдено
- Секреты в открытом виде в *.yaml (коммитить нельзя — проверить .gitignore/историю).
- Нет NetworkPolicy; garage admin API (3903) доступен через Ingress.
### Сделано
- `hardening.yaml`: default-deny Ingress для namespace garage/postgres/langchain + явные разрешения (traefik→langchain:8000, langchain→postgres:5432, traefik+same-ns→garage).
### Проверено
- `kubectl apply --dry-run=server` + apply — OK.
- langchain /healthz через traefik — 200 ok; forgejo — 200; pg_isready — accepting connections.
### Осталось
- securityContext (runAsNonRoot) — требует смены образов, отдельная итерация.
- Убрать/закрыть admin-Ingress garage (нужен auth-proxy или IP-allowlist) — обсудить с владельцем.

## Итерация 2 — Тестирование + Документация (2026-12-23)
### Сделано
- Smoke-скрипт `k8s-docs/scripts/smoke.sh`: healthz langchain, forgejo, pg_isready, postgres-ping, s3 endpoint.
- План итераций зафиксирован в docs (этот файл), записи по протоколу навыка.

## Критерии готовности итерации
- `kubectl apply` без ошибок, все поды Running/Ready.
- Smoke-тесты зелёные. Docs обновлены в том же изменении.
