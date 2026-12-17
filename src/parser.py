
from dataclasses import dataclass
from typing import List, Union
from .lexer import Token, TokenType


@dataclass
class NumberLiteral:
    value: str
    line: int = 0
    col: int = 0


@dataclass
class StringLiteral:
    value: str
    line: int = 0
    col: int = 0


@dataclass
class ArrayLiteral:
    elements: List
    line: int = 0
    col: int = 0


@dataclass
class ConstantRef:
    name: str
    line: int = 0
    col: int = 0


@dataclass
class Assignment:
    name: str
    value: Union[
        'NumberLiteral', 'StringLiteral', 'ArrayLiteral', 'ConstantRef'
    ]
    line: int = 0
    col: int = 0


@dataclass
class ConstantDef:
    name: str
    value: Union['NumberLiteral', 'StringLiteral', 'ArrayLiteral']
    line: int = 0
    col: int = 0


@dataclass
class Program:
    declarations: List[Union[Assignment, ConstantDef]]


class ParseError(Exception):
    def __init__(self, message: str, token: Token = None):
        self.token = token
        if token:
            super().__init__(
                f"Parse error at line {token.line}, col {token.col}: {message}"
            )
        else:
            super().__init__(f"Parse error: {message}")


class Parser:
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos = 0

    def current(self) -> Token:
        return self.tokens[self.pos]

    def expect(self, token_type: TokenType) -> Token:
        token = self.current()
        if token.type != token_type:
            raise ParseError(
                f"Expected {token_type.name}, got {token.type.name}", token
            )
        self.pos += 1
        return token

    def parse(self) -> Program:
        declarations = []
        while self.current().type != TokenType.EOF:
            decl = self._parse_declaration()
            if decl is not None:
                declarations.append(decl)
        return Program(declarations)

    def _parse_declaration(self):
        token = self.current()
        if token.type == TokenType.DEF:
            return self._parse_constant_def()
        if token.type == TokenType.NAME:
            return self._parse_assignment()
        raise ParseError(f"Unexpected token: {token.type.name}", token)

    def _parse_constant_def(self):
        token = self.expect(TokenType.DEF)
        name_token = self.expect(TokenType.NAME)
        self.expect(TokenType.ASSIGN)
        value = self._parse_value()
        self.expect(TokenType.SEMICOLON)
        return ConstantDef(name_token.value, value, token.line, token.col)

    def _parse_assignment(self):
        name_token = self.expect(TokenType.NAME)
        self.expect(TokenType.EQUALS)
        value = self._parse_value()
        if self.current().type == TokenType.SEMICOLON:
            self.pos += 1
        return Assignment(
            name_token.value, value, name_token.line, name_token.col
        )

    def _parse_value(self):
        token = self.current()
        if token.type == TokenType.NUMBER:
            self.pos += 1
            return NumberLiteral(token.value, token.line, token.col)
        if token.type == TokenType.STRING:
            self.pos += 1
            return StringLiteral(token.value, token.line, token.col)
        if token.type == TokenType.LPAREN:
            return self._parse_array()
        if token.type == TokenType.PIPE:
            return self._parse_constant_ref()
        raise ParseError(f"Expected value, got {token.type.name}", token)

    def _parse_array(self):
        token = self.expect(TokenType.LPAREN)
        self.expect(TokenType.LIST)
        elements = []
        while self.current().type != TokenType.RPAREN:
            elements.append(self._parse_value())
        self.expect(TokenType.RPAREN)
        return ArrayLiteral(elements, token.line, token.col)

    def _parse_constant_ref(self):
        token = self.expect(TokenType.PIPE)
        name_token = self.expect(TokenType.NAME)
        self.expect(TokenType.PIPE)
        return ConstantRef(name_token.value, token.line, token.col)


def parse(tokens: List[Token]) -> Program:
    parser = Parser(tokens)
    return parser.parse()