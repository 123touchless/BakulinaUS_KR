
from src.lexer import tokenize
from src.parser import parse
from src.translator import to_toml


EXPECTED_LINES = 2


def test_translate_number():
    ast = parse(tokenize("port = 8080"))
    assert to_toml(ast).strip() == "port = 8080"


def test_translate_string():
    ast = parse(tokenize('host = @"localhost"'))
    assert to_toml(ast).strip() == 'host = "localhost"'


def test_translate_array():
    ast = parse(tokenize('ips = (list @"1.1.1.1" @"2.2.2.2")'))
    assert to_toml(ast).strip() == 'ips = ["1.1.1.1", "2.2.2.2"]'


def test_translate_binary():
    ast = parse(tokenize("flag = 0b1010"))
    assert to_toml(ast).strip() == "flag = 0b1010"


def test_translate_multiple():
    source = 'host = @"localhost"\nport = 8080'
    ast = parse(tokenize(source))
    lines = to_toml(ast).strip().split('\n')
    assert len(lines) == EXPECTED_LINES