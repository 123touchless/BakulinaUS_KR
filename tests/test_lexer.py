
import pytest
from src.lexer import tokenize, TokenType, LexerError


def test_number():
    tokens = tokenize("42")
    assert tokens[0].type == TokenType.NUMBER
    assert tokens[0].value == "42"


def test_binary_number():
    tokens = tokenize("0b1010")
    assert tokens[0].type == TokenType.NUMBER
    assert tokens[0].value == "0b1010"


def test_string():
    tokens = tokenize('@"hello"')
    assert tokens[0].type == TokenType.STRING
    assert tokens[0].value == "hello"


def test_name():
    tokens = tokenize("host")
    assert tokens[0].type == TokenType.NAME
    assert tokens[0].value == "host"


def test_list_keyword():
    tokens = tokenize("list")
    assert tokens[0].type == TokenType.LIST


def test_def_keyword():
    tokens = tokenize("def")
    assert tokens[0].type == TokenType.DEF


def test_operators():
    tokens = tokenize(":= = ; ( ) |")
    types = [t.type for t in tokens if t.type != TokenType.EOF]
    assert types == [
        TokenType.ASSIGN, TokenType.EQUALS, TokenType.SEMICOLON,
        TokenType.LPAREN, TokenType.RPAREN, TokenType.PIPE,
    ]


def test_single_line_comment():
    tokens = tokenize("host # comment\nport = 80")
    names = [
        t.value for t in tokens
        if t.type in (TokenType.NAME, TokenType.NUMBER)
    ]
    assert names == ["host", "80"]


def test_block_comment():
    source = "{{!\nмногострочный\n}}\nhost = 80"
    tokens = tokenize(source)
    assert tokens[0].type == TokenType.NAME
    assert tokens[0].value == "host"


def test_unclosed_block_comment():
    with pytest.raises(LexerError):
        tokenize("{{! unclosed")


def test_unclosed_string():
    with pytest.raises(LexerError):
        tokenize('@"unclosed')


def test_unexpected_character():
    with pytest.raises(LexerError):
        tokenize("@")