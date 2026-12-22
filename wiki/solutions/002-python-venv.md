# Решение 002: Python-окружение в песочнице (PEP 668)
Дата: 2026-12-22 · Статус: проверено · Теги: python, pip, venv

**Проблема**: системный pip отклоняет установку пакетов (externally-managed environment).

**Решение**: использовать Python из venv Unsloth Studio:
venv-python -m pip install <packages>; запускать скрипты только этим интерпретатором.
В venv уже есть: python-pptx, python-docx, openpyxl, markitdown.

**Где применимо**: навыки office-*; любой Python-скрипт в студии.
