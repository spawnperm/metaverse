---
name: office-documents-docx-xlsx
description: 'Создание, чтение и редактирование офисных документов Word (.docx) и
  Excel (.xlsx): отчёты, договоры, таблицы с формулами. Использовать, когда пользователь
  просит documento Word/Excel, отчёт, таблицу или правку .docx/.xlsx.'
---

# Навык: офисные документы Word (.docx) и Excel (.xlsx)

## Когда использовать
Пользователь просит создать/отредактировать документ Word, spreadsheet Excel, отчёт, таблицу с расчётами или извлечь содержимое .docx/.xlsx.

## Инструменты (уже установлены)
- `python-docx` — Word
- `openpyxl` — Excel
- `markitdown` — конвертация docx/xlsx/pdf/pptx → markdown для чтения любого офисного файла: `markitdown file.docx`.

## Word (.docx)
```python
import docx
d = docx.Document()
d.add_heading("Заголовок", level=1)
p = d.add_paragraph("Текст.")
p.add_run(" жирный фрагмент").bold = True
t = d.add_table(rows=2, cols=2); t.style = "Light Grid Accent 1"
d.save("document.docx")
```
Правка существующего: `Document("file.docx")`, менять `paragraph.text` / `table.cell(r,c).text`, затем `save`. Стили задавай через `run.font.name`, `size`, `.bold`, `.italic`; нумерованные списки — стиль `"List Number"`.

## Excel (.xlsx)
```python
from openpyxl import Workbook
wb = Workbook(); ws = wb.active; ws.title = "Отчёт"
ws.append(["Товар", "Кол-во", "Цена", "Сумма"])
for r in [(1,"Яблоки",100),(2,"Груши",80)]:
    ws.append([r[1], r[2], None, f"=B{r[0]}*C{r[0]}"])
ws.column_dimensions["A"].width = 20
wb.save("report.xlsx")
```
Ключевые правила:
- Формулы записывай строкой `=SUM(B2:B10)`, `=VLOOKUP(...)` — openpyxl их сохраняет как формулы, но НЕ вычисляет; значения увидят при открытии в Excel/LibreOffice. Для заранее известных чисел пиши числа, не формулы.
- Шапку выделяй (`Font(bold=True)`, заливка `PatternFill`).
- Чтение данных без формул: `load_workbook("f.xlsx", data_only=True)`.

## Проверка готовности
Файл должен существовать после скрипта (`ls -la out.docx`). Назови пользователю файл только по имени — он доступен для скачивания. Для проверки прочитания используй `markitdown`.
