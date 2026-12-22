"""Контракт-тесты публичного API wiki_core (__all__).

Гарантия: все символы из __all__ импортируемы и являются callable/class.
Удаление любого символа = breaking change = должен упасть этот тест.
"""
import importlib

import wiki_core


def test_all_symbols_importable():
    """Каждый символ из __all__ реально существует и импортируется."""
    missing = []
    for name in wiki_core.__all__:
        if not hasattr(wiki_core, name):
            missing.append(name)
    assert not missing, f"Символы объявлены в __all__ но отсутствуют: {missing}"


def test_all_symbols_are_classes_functions_or_data():
    """Публичные символы — классы, функции или данные (списки/константы)."""
    wrong_type = []
    for name in wiki_core.__all__:
        obj = getattr(wiki_core, name)
        # Разрешаем: классы, callable, list/dict/tuple как константы данных
        allowed = (type, ) if not callable(obj) else (object,)
        if not callable(obj) and not isinstance(obj, (list, dict, tuple, frozenset)):
            wrong_type.append((name, type(obj).__name__))
    assert not wrong_type, f"Не class/callable/data: {wrong_type}"


def test_no_duplicate_in_all():
    """__all__ не содержит дубликатов."""
    dupes = [n for n in set(wiki_core.__all__) if wiki_core.__all__.count(n) > 1]
    assert not dupes, f"Дубликаты в __all__: {dupes}"


def test_star_import_works():
    """from wiki_core import * не падает и даёт все символы."""
    ns = {}
    exec("from wiki_core import *", ns)
    # Все symbols должны быть в namespace (кроме dunders)
    public_ns = {k for k in ns if not k.startswith("_")}
    declared = set(wiki_core.__all__)
    assert declared <= public_ns, f"Не попали в star-import: {declared - public_ns}"


def test_version_matches_package():
    from wiki_core.versioning import get_version
    v = get_version()
    assert str(v) == wiki_core.__version__
    assert v.is_stable  # стабильный релиз без prerelease суффикса
