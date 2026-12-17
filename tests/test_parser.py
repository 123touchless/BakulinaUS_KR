
import pytest
from src.lexer import tokenize
from src.parser import (
    parse, Assignment, ConstantDef, NumberLiteral,
    StringLiteral, ArrayLiteral, ConstantRef, ParseError,
)


EXPECTED_ELEMENTS = 2
EXPECTED_DECLARATIONS = 3


def test_assignment_number():
    tokens = tokenize("port = 8080")
    ast = parse(tokens)
    decl = ast.declarations[0]
    assert isinstance(decl, Assignment)
    assert decl.name == "port"
    assert isinstance(decl.value, NumberLiteral)
    assert decl.value.value == "8080"


def test_assignment_string():
    tokens = tokenize('host = @"localhost"')
    ast = parse(tokens)
    decl = ast.declarations[0]
    assert isinstance(decl.value, StringLiteral)
    assert decl.value.value == "localhost"


def test_assignment_array():
    tokens = tokenize('ips = (list @"1.1.1.1" @"2.2.2.2")')
    ast = parse(tokens)
    decl = ast.declarations[0]
    assert isinstance(decl.value, ArrayLiteral)
    assert len(decl.value.elements) == EXPECTED_ELEMENTS


def test_constant_def():
    tokens = tokenize("def MAX := 100;")
    ast = parse(tokens)
    decl = ast.declarations[0]
    assert isinstance(decl, ConstantDef)
    assert decl.name == "MAX"


def test_constant_ref():
    tokens = tokenize("port = |MAX|")
    ast = parse(tokens)
    decl = ast.declarations[0]
    assert isinstance(decl.value, ConstantRef)
    assert decl.value.name == "MAX"


def test_multiple_declarations():
    source = "def A := 1;\nx = |A|;\ny = 42;"
    tokens = tokenize(source)
    ast = parse(tokens)
    assert len(ast.declarations) == EXPECTED_DECLARATIONS


def test_parse_error():
    with pytest.raises(ParseError):
        parse(tokenize("= 42"))