# API Contracts & Schemas (v0.12.0)

Wiki-core использует **pydantic v2** схемы для валидации всех внешних интерфейсов: CLI аргументы, конфигурация из env переменных, будущий HTTP layer.

## Модули

### `wiki_core.schemas.api`
- **WikiIndexRequest**: корень wiki, режим индексирования (full/incremental/force), max_workers 1..16
- **SearchQuery**: query string (≤500 симв.), top_k 1..100, BM25 параметры k1/b с.bounds checking
- **HealthCheckResponse**: статус enum + timestamp + checks dict + version; JSON serializable

### `wiki_core.schemas.config`  
- **ConfigSchema**: вложенные BM25Config/ScannerConfig; log_level validation against allowed set
- **from_env(prefix="WIKI_")**: загрузка из окружения с type coercion; поддерживает JSON для вложенных моделей

## Интеграция в CLI

Пример: `src/wiki_core/cli/index.py` валидирует аргументы через WikiIndexRequest перед выполнением:

```python
from wiki_core.schemas import WikiIndexRequest, IndexMode

req = WikiIndexRequest(root=args.wiki_root, mode=args.mode, max_workers=args.max_workers)
index = build_index(Path(req.root), args.index_path)
```

Ошибка контракта → exit code 2 + сообщение "CONTRACT ERROR: ..." вместо traceback.

## Тестирование

Все схемы покрыты тестами в `tests/test_schemas.py`:
- Валидные значения проходят
- Границы диапазонов проверяются (ge/le validators)
- Invalid input выбрасывает ValidationError с осмысленным сообщением
- Pydantic v2 совместимость (model_fields вместо __fields__)

## Будущее расширение

Схемы готовы для использования в FastAPI/Flask endpoints без переписывания — достаточно добавить route handlers который принимают/возвращают эти типы. OpenAPI spec можно генерировать автоматически из pydantic definitions.
