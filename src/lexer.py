
from enum import Enum, auto
from dataclasses import dataclass
class TokenType(Enum):
    NUMBER = auto()
    STRING = auto()
    NAME = auto()
    LPAREN = auto()
    RPAREN = auto()
    LIST = auto()
    DEF = auto()
    ASSIGN = auto()
    SEMICOLON = auto()
    EQUALS = auto()
    PIPE = auto()
    EOF = auto()


SIMPLE_TOKENS = {
    '=': TokenType.EQUALS, ';': TokenType.SEMICOLON,
    '(': TokenType.LPAREN, ')': TokenType.RPAREN,
    '|': TokenType.PIPE,
}


@dataclass
class Token:
    type: TokenType
    value: str
    line: int
    col: int


class LexerError(Exception):
    def __init__(self, message: str, line: int, col: int):
        self.line = line
        self.col = col
        super().__init__(
            f"Lexer error at line {line}, col {col}: {message}"
        )


def _skip_block_comment(source: str, i: int, line: int, col: int):
    end = source.find('}}', i + 3)
    if end == -1:
        raise LexerError("Unclosed block comment", line, col)
    for j in range(i, end + 2):
        if source[j] == '\n':
            line += 1
            col = 1
        else:
            col += 1
    return end + 2, line, col


def _read_string(source: str, i: int, line: int, col: int):
    start_line, start_col = line, col
    j = i + 2
    while j < len(source) and source[j] != '"':
        if source[j] == '\n':
            line += 1
            col = 1
        else:
            col += 1
        j += 1
    if j >= len(source):
        raise LexerError("Unclosed string", start_line, start_col)
    value = source[i + 2:j]
    token = Token(TokenType.STRING, value, start_line, start_col)
    return token, j + 1, line, col + 1


def _read_binary(source: str, i: int, line: int, col: int):
    start_line, start_col = line, col
    j = i + 2
    while j < len(source) and source[j] in '01':
        j += 1
    if j == i + 2:
        raise LexerError("Invalid binary number", line, col)
    value = source[i:j]
    token = Token(TokenType.NUMBER, value, start_line, start_col)
    return token, j, line, col + (j - i)


def _read_number(source: str, i: int, line: int, col: int):
    start_line, start_col = line, col
    j = i
    while j < len(source) and source[j].isdigit():
        j += 1
    value = source[i:j]
    token = Token(TokenType.NUMBER, value, start_line, start_col)
    return token, j, line, col + (j - i)


def _read_name(source: str, i: int, line: int, col: int):
    start_line, start_col = line, col
    j = i
    while j < len(source) and (source[j].isalnum() or source[j] == '_'):
        j += 1
    value = source[i:j]
    if value == 'list':
        tt = TokenType.LIST
    elif value == 'def':
        tt = TokenType.DEF
    else:
        tt = TokenType.NAME
    return Token(tt, value, start_line, start_col), j, line, col + (j - i)


def _skip_ignored(source: str, i: int, line: int, col: int):

    ch = source[i]
    if ch in ' \t\r':
        return i + 1, line, col + 1
    if ch == '\n':
        return i + 1, line + 1, 1
    if ch == '#':
        end = source.find('\n', i)
        return (len(source) if end == -1 else end), line, col
    if source.startswith('{{!', i):
        return _skip_block_comment(source, i, line, col)
    return i, line, col


def _read_operator(source: str, i: int, line: int, col: int):
    if source.startswith(':=', i):
        token = Token(TokenType.ASSIGN, ':=', line, col)
    elif source[i] in SIMPLE_TOKENS:
        token = Token(SIMPLE_TOKENS[source[i]], source[i], line, col)
    else:
        raise LexerError(f"Unexpected character: {source[i]!r}", line, col)
    length = len(token.value)
    return token, i + length, line, col + length


def _read_token(source: str, i: int, line: int, col: int):
    if source.startswith('@"', i):
        return _read_string(source, i, line, col)
    if source.startswith(('0b', '0B'), i):
        return _read_binary(source, i, line, col)
    if source[i].isdigit():
        return _read_number(source, i, line, col)
    if source[i].isalpha():
        return _read_name(source, i, line, col)
    return _read_operator(source, i, line, col)


def tokenize(source: str) -> list:
    tokens = []
    line, col, i = 1, 1, 0

    while i < len(source):
        next_i, line, col = _skip_ignored(source, i, line, col)
        if next_i != i:
            i = next_i
            continue
        token, i, line, col = _read_token(source, i, line, col)
        tokens.append(token)

    tokens.append(Token(TokenType.EOF, '', line, col))
    return tokens
