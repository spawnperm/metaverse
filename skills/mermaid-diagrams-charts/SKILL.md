---
name: mermaid-diagrams-charts
description: 'Формирование блок-схем и диаграмм (flowchart, sequence, class, mindmap,
  Gantt, kanban) через Mermaid: генерация .mmd, рендер в SVG/PNG, вставка в документы.
  Использовать при просьбах нарисовать схему, диаграмму, план проекта или визуализировать
  процесс.'
---

# Навык: блок-схемы и диаграммы (Mermaid)

## Когда использовать
Пользователь просит блок-схему,流程图/process flow, diagram времени/Gantt, mind map, последовательность (sequence), классы, ER-диаграмму или любую визуализацию структуры/процесса/плана.

## Генерация кода
Создай файл `diagram.mmd` с содержимым Mermaid. Примеры синтаксиса:

**Flowchart**:
```mermaid
graph TD
  A[Начало] --> B{Условие}
  B -- Да --> C[(Данные)]
  B -- Нет --> D[/Ввод/]
```

**Sequence**:
```mermaid
sequenceDiagram
  User->>API: POST /login
  API-->>User: 200 OK
```

**Class**:
```mermaid
classDiagram
  Animal <|-- Duck
  Animal: +int age
```

**Mindmap**:
```mermaid
mindmap
  root((Центр))
    Ветка1
      Листья1a
    Ветка2
```

**Gantt** (для планирования):
```mermaid
gantt
  title План проекта
  dateFormat YYYY-MM-DD
  section Этап I
    Задача A :a1, 2024-01-01, 7d
    Задача B after a1, 5d
  section Этап II
    Задача C :crit, 2024-01-10, 10d
```
Критические задачи помечай `:crit`. Ставь даты явно или используй `after`, `until`. Добавляй milestones ключевыми датами без длительности.

**Kanban** (новая поддержка в mermaid v9+):
```mermaid
kanban
  column TODO
    task1 id=t1 [Описание]
  column InProgress
    task2 id=t2 @userassigned
  column Done
    task3 id=t3 done=true
```
Не все версии поддерживают kanban нативно — для надёжности можно делать mindmap или обычный flowchart с разделами через subgraphs.

## Рендеринг (проверено в этой среде)
1. **SVG через Kroki.io (рекомендуется, работает без браузера)**:
   ```bash
   curl -s "https://kroki.io/mermaid/svg" --data-binary @diagram.mmd -H "Content-Type: text/plain" -o out.svg
   ```
2. **PNG через Kroki.io** — для вставки в PPTX/DOCX (python-pptx не принимает SVG!):
   ```bash
   curl -s "https://kroki.io/mermaid/png" --data-binary @diagram.mmd -H "Content-Type: text/plain" -o out.png
   file out.png   # проверить, что это PNG
   ```
3. **SVG→PNG локально**: `convert out.svg out.png` (ImageMagick доступен).
4. **mmdc (@mermaid-js/mermaid-cli)** — установим, но puppeteer-рендеринг требует скачивания Chrome, которое в этой песочнице падает. Не трать время: используй Kroki (п.1–2). Node есть по пути `/home/mirovisor/.unsloth/node/bin` (добавь в PATH), npm/npx там же.
5. **HTML-превью для пользователя** — страница с `<script src="https://cdn.jsdelivr.net/npm/mermaid/dist/mermaid.min.js"></script>` и `<pre class="mermaid">код</pre>`,initialize({startOnLoad:true}).
6. **Для вставки в Office** — получи PNG (п.2), затем `add_picture` (python-pptx) или `add_picture`/run.add_picture (python-docx).

Проверка результата: убедись, что файл создан (`ls out.*`). Если нужен интерактив — запусти web-viewer и покажи пользователю ссылку или открой его в браузере. Для сложных диаграмм (>30 узлов) рекомендую разбивать на подграфы или упрощать связи до читаемости.
