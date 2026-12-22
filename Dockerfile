# wiki-core v0.10: воспроизводимое окружение для CI и локального запуска
FROM python:3.12-slim

WORKDIR /app

COPY pyproject.toml README.md ./
COPY src/ src/
COPY scripts/ scripts/
RUN pip install --no-cache-dir -e ".[dev]" 2>/dev/null || pip install --no-cache-dir -e .

# Непривилегированный пользователь (contour Secure из 11 контуров)
RUN useradd -m -u 1000 agent && chown -R agent:agent /app
USER agent

# Health-check по умолчанию; переопределяется command
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
  CMD python3 -m wiki_core.cli.health --json | python3 -c "import json,sys; exit(0 if json.load(sys.stdin)['healthy'] else 1)"

CMD ["python3", "-m", "wiki_core.cli.retro"]
