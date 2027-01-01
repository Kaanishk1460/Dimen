

from dataclasses import dataclass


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
    value: float | int
    line: int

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
    line: int

@dataclass(slots=True)
class StringLiteral:
    value: str
    line: int

@dataclass(slots=True)
class UnitIdent:
    name: str
    line: int

@dataclass(slots=True)
class UnitBinaryExpr:
    left: object
    operator: str
    right: object
    line: int

@dataclass(slots=True)
class UnitPowerExpr:
    base: object
    exponent: int
    line: int

@dataclass(slots=True)
class QuantityExpr:
    value: object
    unit: object
    line: int

@dataclass(slots=True)
class CallExpr:
    callee: str
    args: list
    line: int
