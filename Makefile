# DevOps-команды проекта: make <target>
.PHONY: install test lint fmt security index search retro import clean docker-build docker-run

PY ?= python3
PIP ?= pip

install:            ## Установка пакета с dev-зависимостями
	$(PIP) install -e ".[dev]"

test:               ## Все тесты с покрытием
	$(PY) -m pytest tests/ -v --cov=wiki_core --cov-report=term-missing --cov-fail-under=85

test-fast:          ## Быстрый прогон без покрытия
	$(PY) -m pytest tests/ -x -q

lint:               ## Ruff + mypy
	ruff check src/ tests/
	ruff format --check src/ tests/
	mypy src/wiki_core --ignore-missing-imports

fmt:                ## Автоформатирование
	ruff check --fix src/ tests/
	ruff format src/ tests/

security:           ## Скан секретов (gate для коммита)
	$(PY) -c "from pathlib import Path; from wiki_core.security import scan_tree; r = scan_tree(Path('.')); print(r.report()); exit(1 if r.critical_count else 0)"

index:              ## Построить индекс локальной wiki
	$(PY) -m wiki_core.cli.index $(HOME)/UnslothWiki

search Q=$(query):  ## Поиск по индексу: make search Q="запрос"
	$(PY) -m wiki_core.cli.search "$(Q)" --top 5

retro:              ## Ретроспектива-quality записей
	$(PY) -m wiki_core.cli.retro $(HOME)/UnslothWiki/solutions

import:             ## Импорт находок из сессий агентов
	$(PY) -m wiki_core.cli.import_sessions --agent all

clean:              ## Очистка артефактов
	rm -rf build/ dist/ *.egg-info .pytest_cache .coverage htmlcov src/*.egg-info

docker-build:       ## Сборка образа
	docker build -t wiki-core:latest .

docker-run:         ## Запуск ретро в контейнере
\nhealth:				## Health-check экосистемы
	$(PY) -m wiki_core.cli.health $(HOME)/UnslothWiki --configs configs
	docker run --rm -v $(HOME)/UnslothWiki:/data wiki-core:latest python3 -m wiki_core.cli.retro /data/solutions

agents-list:              ## Сводка каталога агентов
	$(PY) -m wiki_core.cli.agents list

agents-validate:          ## Валидация ссылок каталога
	$(PY) -m wiki_core.cli.agents validate

agents-info Q=$(agent):   ## Детали агента: make agents-info Q=dsh
	$(PY) -m wiki_core.cli.agents info "$(Q)"

dashboard:                ## Объединённый отчёт: health + agents + metrics
	@echo "=== HEALTH ===" && $(PY) -m wiki_core.cli.health --wiki-root $(HOME)/UnslothWiki 2>/dev/null || true
	@echo "" && echo "=== AGENTS ===" && $(PY) -m wiki_core.cli.agents active
	@echo "" && echo "=== METRICS ===" && $(PY) -c "from wiki_core.metrics import get_metrics; import json; print(json.dumps(get_metrics().snapshot().to_dict(), indent=2))"

viewer:                   ## Генерация HTML viewer каталога
	$(PY) scripts/generate_catalog_viewer.py --output docs/agents-viewer.html

index-json:                 ## Построить индекс + JSON output (для CI/scripts)
	$(PY) -m wiki_core.cli.index $(HOME)/UnslothWiki --json

search-json Q=$(query):     ## Поиск + JSON: make search-json Q="запрос"
	$(PY) -m wiki_core.cli.search "$(Q)" --json --top 5

retro-json:                 ## Ретроспектива + JSON отчёт
	$(PY) -m wiki_core.cli.retro $(HOME)/UnslothWiki/solutions --json

import-json:                ## Импорт сессий + JSON summary
	$(PY) -m wiki_core.cli.import_sessions --agent all --json

health-json:                ## Health check + JSON (machine-readable monitoring)
	$(PY) -m wiki_core.cli.health --wiki-root $(HOME)/UnslothWiki --json

agents-json:                ## Каталог агентов + JSON
	$(PY) -m wiki_core.cli.agents list --json
