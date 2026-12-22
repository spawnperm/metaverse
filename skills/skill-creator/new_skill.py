#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""skill-creator: скаффолдер навыков студии (metaverse).

Создаёт skills/<name>/SKILL.md по шаблону студии (+ опциональный тест),
валидирует kebab-case имя, не перезаписывает существующее. Только stdlib.
"""
import argparse
import os
import re
import sys

NAME_RX = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FENCE = chr(96) * 3

TEMPLATE = """---
name: {name}
description: '{description}'
---

# Навык: {title}

## Что это
<одно предложение: узкая задача навыка>

## Когда использовать
- <триггер 1>

## Проверенные факты среды (YYYY-MM-DD)
- <путь к бинарнику / ловушка / подтверждённый факт>

## Как использовать
{fence}bash
<команды>
{fence}

## Жёсткие правила
- Секреты только через env; не коммитить ключи.
- <правило навыка>
"""

TEST_TEMPLATE = ("#!/usr/bin/env python3\n"
                 "# Тесты навыка {name} (заглушка: замените на проверку логики навыка).\n"
                 "import unittest\n\n\n"
                 "class TestSkill(unittest.TestCase):\n"
                 "    def test_placeholder(self):\n"
                 "        self.assertTrue(True)\n\n\n"
                 "if __name__ == \"__main__\":\n"
                 "    unittest.main()\n")


def create_skill(name, root="skills", description=None, with_tests=False, title=None):
    if not NAME_RX.match(name):
        raise ValueError("имя навыка должно быть kebab-case: " + repr(name))
    folder = os.path.join(root, name)
    if os.path.exists(folder):
        raise FileExistsError("навык уже существует: " + folder + " (обновляйте, не дублируйте)")
    os.makedirs(folder)
    desc = description or ("<описание: что делает " + name + " и когда применять>")
    content = TEMPLATE.format(name=name, description=desc, title=title or name, fence=FENCE)
    skill_path = os.path.join(folder, "SKILL.md")
    with open(skill_path, "w", encoding="utf-8") as f:
        f.write(content)
    created = [skill_path]
    if with_tests:
        tp = os.path.join(folder, "test_" + name.replace("-", "_") + ".py")
        with open(tp, "w", encoding="utf-8") as f:
            f.write(TEST_TEMPLATE.format(name=name))
        created.append(tp)
    return created


def main(argv=None):
    ap = argparse.ArgumentParser(description="Создать навык по шаблону студии")
    ap.add_argument("name")
    ap.add_argument("--root", default="skills")
    ap.add_argument("--description")
    ap.add_argument("--title")
    ap.add_argument("--with-tests", action="store_true")
    a = ap.parse_args(argv)
    try:
        created = create_skill(a.name, a.root, a.description, a.with_tests, a.title)
    except (ValueError, FileExistsError) as e:
        print("Ошибка: " + str(e), file=sys.stderr)
        return 2
    for p in created:
        print("создано:", p)
    print("Дальше: заполни секции, добавь проверенные факты среды, прогони repo-hygiene.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
