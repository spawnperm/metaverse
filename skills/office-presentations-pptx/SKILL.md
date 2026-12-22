---
name: office-presentations-pptx
description: Создание, чтение и редактирование презентаций PowerPoint (.pptx) через
  python-pptx. Использовать, когда пользователя просит сделать слайды, презентацию,
  отчёт-слайды или изменить существующий .pptx.
---

# Навык: презентации PowerPoint (.pptx)

## Когда использовать
Пользователь просит создать презентацию, слайды, отредактировать существующий .pptx или извлечь текст из презентации.

## Инструменты
ВАЖНО о среде (проверено): системный `python3/pip3` (/usr/bin) запрещает установку пакетов (PEP 668). Используй Python из venv Unsloth Studio:
```bash
PY=/home/mirovisor/.unsloth/studio/unsloth_studio/bin/python3
$PY -m pip install python-pptx python-docx openpyxl   # если ещё не установлены
$PY script.py                                          # запуск скриптов только через этот PY!
```
Для конвертации pptx→markdown для чтения: `$PY -m markitdown presentation.pptx`.

ВАЖНО: python-pptx НЕ принимает SVG-картинки (PIL их не понимает). Вставляй растровые PNG/JPG. Если диаграмма в SVG — сначала сконвертируй: `convert diagram.svg diagram.png` (ImageMagick есть в системе) или получи PNG напрямую из Kroki (см. навык mermaid-diagrams-charts).

## Создание презентации
1. Определи структуру: титульный слайд, затем содержательные слайды (заголовок + буллеты), при необходимости — слайды с таблицами/диаграммами (картинками через `add_picture`).
2. Пиши скрипт Python и запускай его через терминал. Базовый шаблон:

```python
from pptx import Presentation
from pptx.util import Inches, Pt
prs = Presentation()
prs.slide_width = Inches(13.33); prs.slide_height = Inches(7.5)  # 16:9

# Титульный
slide = prs.slides.add_slide(prs.slide_layouts[0])
slide.shapes.title.text = "Заголовок доклада"
slide.placeholders[1].text = "Подзаголовок"

# Контентный
layout = prs.slide_layouts[1]
slide = prs.slides.add_slide(layout)
slide.shapes.title.text = "Раздел"
body = slide.placeholders[1].text_frame
for i, point in enumerate(["Пункт 1", "Пункт 2"]):
    p = body.paragraphs[0] if i == 0 else body.add_paragraph()
    p.text = point
    p.level = 0

prs.save("presentation.pptx")
```

3. Оформляй единообразно: задавай шрифт и размер явно (`run.font.size = Pt(18)`), не перегружай слайд — максимум 5–7 буллетов.
4. Таблицы: `slide.shapes.add_table(rows, cols, left, top, width, height).table`; заполняй `cell.text`, при желании крась заголовки через `cell.fill`.
5. Графики/диаграммы на слайде: генерируй картинку через matplotlib и вставляй `add_picture` (проще и надёжнее нативных чартов python-pptx).

## Чтение и правка готового файла
- Прочитать весь текст: `markitdown file.pptx`.
- Открыть существующий: `Presentation("file.pptx")`, пройти по `prs.slides`, найти нужный слайд/placeholder, заменить `.text`.
- Новые слайды добавляются только в конец; порядок можно менять перестановкой элементов `prs.slides._sldIdLst`.

## Проверка готовности
Убедись, что файл существует (`ls -la out.pptx`), и скажи пользователю имя файла — он будет доступен для скачивания, называй файл только по имени.
