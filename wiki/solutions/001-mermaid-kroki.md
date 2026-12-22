# Решение 001: Рендеринг Mermaid-диаграмм без браузера в песочнице
Дата: 2026-12-22 · Статус: проверено · Теги: mermaid, diagrams, kroki

**Проблема**: mermaid-cli требует headless-браузер; его скачивание в песочнице падает.

**Решение**: сервис Kroki.io через HTTP POST:
curl -s "https://kroki.io/mermaid/png" --data-binary @diagram.mmd -H "Content-Type: text/plain" -o out.png
PNG нужен для вставки в Office-документы (python-pptx не принимает SVG).

**Где применимо**: навык mermaid-diagrams-charts; задачи «нарисуй схему».
