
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
    return Token(TokenType.STRING, value, start_line, start_col), j + 1, line, col + 1


def _read_binary(source: str, i: int, line: int, col: int):
    start_line, start_col = line, col
    j = i + 2
    while j < len(source) and source[j] in '01':
        j += 1
    if j == i + 2:
        raise LexerError("Invalid binary number", line, col)
    value = source[i:j]
    return Token(TokenType.NUMBER, value, start_line, start_col), j, line, col + (j - i)


def _read_number(source: str, i: int, line: int, col: int):
    start_line, start_col = line, col
    j = i
    while j < len(source) and source[j].isdigit():
        j += 1
    value = source[i:j]
    return Token(TokenType.NUMBER, value, start_line, start_col), j, line, col + (j - i)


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


def tokenize(source: str) -> list:
    tokens = []
    line, col, i = 1, 1, 0

    while i < len(source):
        ch = source[i]

        if ch in ' \t\r':
            i += 1
            col += 1
            continue
        if ch == '\n':
            i += 1
            line += 1
            col = 1
            continue

        if ch == '#':
            while i < len(source) and source[i] != '\n':
                i += 1
            continue

        if i + 2 < len(source) and source[i:i + 3] == '{{!':
            i, line, col = _skip_block_comment(source, i, line, col)
            continue

        if ch == '@' and i + 1 < len(source) and source[i + 1] == '"':
            tok, i, line, col = _read_string(source, i, line, col)
            tokens.append(tok)
            continue

        if ch == '0' and i + 1 < len(source) and source[i + 1] in 'bB':
            tok, i, line, col = _read_binary(source, i, line, col)
            tokens.append(tok)
            continue

        if ch.isdigit():
            tok, i, line, col = _read_number(source, i, line, col)
            tokens.append(tok)
            continue

        if ch.isalpha():
            tok, i, line, col = _read_name(source, i, line, col)
            tokens.append(tok)
            continue

        if ch == ':' and i + 1 < len(source) and source[i + 1] == '=':
            tokens.append(Token(TokenType.ASSIGN, ':=', line, col))
            i += 2
            col += 2
            continue

        simple = {
            '=': TokenType.EQUALS, ';': TokenType.SEMICOLON,
            '(': TokenType.LPAREN, ')': TokenType.RPAREN,
            '|': TokenType.PIPE,
        }
        if ch in simple:
            tokens.append(Token(simple[ch], ch, line, col))
            i += 1
            col += 1
            continue

        raise LexerError(f"Unexpected character: {ch!r}", line, col)

    tokens.append(Token(TokenType.EOF, '', line, col))
    return tokens