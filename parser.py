from dataclasses import dataclass, field
from lexer import Token
from errors import ParserError

@dataclass(slots=True)
class Program:
    statements: list

@dataclass(slots=True)
class AssignStmt:
    name: str
    value: object
    line: int

@dataclass(slots=True)
class BinaryExpr:
    left: object
    operator: str
    right: object
    line: int

@dataclass(slots=True)
class UnaryExpr:
    operator: str
    operand: object
    line: int

@dataclass(slots=True)
class NumberLiteral:
    value: float

@dataclass(slots=True)
class IdentExpr:
    name: str
    line: int

@dataclass(slots=True)
class ExprStmt:
    expr: object
    line: int

@dataclass(slots=True)
class BoolLiteral:
    value: bool

@dataclass(slots=True)
class StringLiteral:
    value: str
    line: int


@dataclass(slots=True)
class Parser:
    tokens: list[Token]
    pos: int = 0
    _len: int = field(init=False)
    tok: Token = field(init=False)

    def __post_init__(self):
        self._len = len(self.tokens)
        self.tok = self.tokens[0]

    def current(self):
        return self.tok
    def advance(self) -> Token:
        prev = self.tok
        if self.pos + 1 < self._len:
            self.pos += 1
            self.tok = self.tokens[self.pos]
        return prev

    def peek(self, offset:int = 1) -> Token:
        idx = self.pos + offset
        return self.tokens[idx] if idx < self._len else self.tokens[-1]

    def match(self, *types):
        if self.tok.type in types:
            self.advance()
            return True
        return False

    def expect(self, token_type:str, message: str):
        if self.tok.type == token_type:
            return self.advance()
        raise ParserError(message, self.tok.line)

    def skip_newlines(self):
        while self.tok.type == "NEWLINE":
            self.advance()
