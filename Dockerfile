# wiki-core v0.12: multi-stage, pinned deps, non-root, healthcheck (итерация A: инфраструктура)
# Stage 1: builder с dev-зависимостями для сборки
FROM python:3.12-slim AS builder

WORKDIR /build

COPY pyproject.toml README.md ./
COPY src/ src/
COPY tools/ tools/

RUN pip install --no-cache-dir build && python -m build --wheel

# Stage 2: runtime — минимальный образ только с prod-зависимостями
FROM python:3.12-slim AS runtime

LABEL org.opencontainers.image.source="https://github.com/spawnperm/metaverse" \
      org.opencontainers.image.description="Evolutionary knowledge base core for agent ecosystems" \
      org.opencontainers.image.licenses="MIT"

WORKDIR /app

# Копируем wheel из builder и устанавливаем без dev extras
COPY --from=builder /build/dist/*.whl /tmp/
RUN pip install --no-cache-dir /tmp/*.whl && rm /tmp/*.whl

# Непривилегированный пользователь
RUN useradd -m -u 1000 agent && chown -R agent:agent /app
USER agent

# Health-check по умолчанию; переопределяется command
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
  CMD python3 -m wiki_core.cli.health --json | python3 -c "import json,sys; exit(0 if json.load(sys.stdin)['healthy'] else 1)"

CMD ["python3", "-m", "wiki_core.cli.retro"]
