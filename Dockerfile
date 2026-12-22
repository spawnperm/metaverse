# Воспроизводимое окружение wiki-core для CI и локального запуска
FROM python:3.12-slim

WORKDIR /app

# Системные зависимости минимальны (только для mermaid-kroki не нужны — всё через HTTP)
COPY pyproject.toml README.md ./
COPY src/ src/
RUN pip install --no-cache-dir -e ".[dev]"

# Непривилегированный пользователь (contour 11: Secure)
RUN useradd -m -u 1000 agent && chown -R agent:agent /app
USER agent

# По умолчанию — ретроспектива; переопределяется command в docker run
CMD ["python3", "-m", "wiki_core.cli.retro"]
