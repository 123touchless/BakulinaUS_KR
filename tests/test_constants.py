

import pytest
from src.lexer import tokenize
from src.parser import parse
from src.constants import resolve_constants, ConstantError
from src.translator import to_toml


def test_simple_constant():
    source = "def MAX := 100;\nport = |MAX|;"
    ast = parse(tokenize(source))
    resolve_constants(ast)
    assert "port = 100" in to_toml(ast)


def test_string_constant():
    source = 'def HOST := @"localhost";\nhost = |HOST|;'
    ast = parse(tokenize(source))
    resolve_constants(ast)
    assert 'host = "localhost"' in to_toml(ast)


def test_undefined_constant():
    with pytest.raises(ConstantError):
        ast = parse(tokenize("port = |UNDEFINED|;"))
        resolve_constants(ast)


def test_duplicate_constant():
    with pytest.raises(ConstantError):
        ast = parse(tokenize("def A := 1;\ndef A := 2;"))
        resolve_constants(ast)


def test_constant_in_array():
    source = "def VAL := 42;\narr = (list |VAL| 100);"
    ast = parse(tokenize(source))
    resolve_constants(ast)
    assert "arr = [42, 100]" in to_toml(ast)