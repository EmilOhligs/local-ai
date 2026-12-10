from datetime import date

import pytest

from business_days import add_business_days


def test_simple():
    assert add_business_days(date(2026, 12, 7), 3) == date(2026, 12, 10)


def test_negative():
    with pytest.raises(ValueError):
        add_business_days(date(2026, 12, 7), -1)





def test_standard_library_only():
    import ast
    import sys

    import business_days

    with open(business_days.__file__, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            names = [node.module or ""]
        else:
            continue
        for name in names:
            assert name.split(".")[0] in sys.stdlib_module_names, name


def test_weekend_and_holidays():
    assert add_business_days(date(2026, 12, 11), 1) == date(2026, 12, 14)
    assert add_business_days(date(2026, 12, 23), 2, frozenset({date(2026, 12, 24), date(2026, 12, 25)})) == date(2026, 12, 29)
    assert add_business_days(date(2026, 12, 12), 0) == date(2026, 12, 12)
