from dataclasses import dataclass
from lexer import Token
from errors import ParserError

@dataclass(frozen=True)
class Program:
    statements: list

@dataclass(frozen=True)
class AssignStmt:
    name: str
    value: object
    line: int

@dataclass(frozen=True)
class BinaryExpr:
    left: object
    operator: str
    right: object
    line: int

@dataclass(frozen=True)
class UnaryExpr:
    operator: str
    operand: object
    line: int

@dataclass(frozen=True)
class NumberLiteral:
    value: float
    line: int

@dataclass(frozen=True)
class IdentExpr:
    name: str
    line: int

@dataclass(frozen=True)
class ExprStmt:
    expr: object
    line: int

@dataclass(frozen=True)
class BoolLiteral:
    value: bool
    line: int

@dataclass(frozen=True)
class StringLiteral:
    value: str
    line: int