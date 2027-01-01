from dataclasses import dataclass, field
from dimensions import Dimensions, DIMENSIONLESS
from ast_nodes import *
from errors import SemanticError
from errors import DimensionMismatchError


UNIT_TABLE = {
    "m": Dimensions(length=1),
    "s": Dimensions(time=1),
    "kg": Dimensions(mass=1),
    "A": Dimensions(current=1),
    "K": Dimensions(temperature=1),
    "mol": Dimensions(amount=1),
    "cd": Dimensions(luminous_intensity=1),
}


@dataclass(frozen=True, slots=True)
class DimType:
    """Compile-time type descriptor stored in the symbol table."""
    kind: str  # "quantity" | "bool" | "string" | "unit"
    dimensions: Dimensions = DIMENSIONLESS

# Pre-allocated singleton types for scalars, booleans, and strings
SCALAR_TYPE = DimType("quantity", DIMENSIONLESS)
BOOL_TYPE = DimType("bool")
STRING_TYPE = DimType("string")

@dataclass(slots=True)
class SemanticAnalyzer:
    program: Program
    symbols: dict[str, DimType] = field(default_factory=dict)
    _dispatch: dict[type, callable] = field(init=False, default_factory=dict)
    expr_types: dict[int, DimType] = field(default_factory=dict)

    def __post_init__(self):
        for cls in (
            Program,
            AssignStmt,
            ExprStmt,
            BinaryExpr,
            UnaryExpr,
            NumberLiteral,
            IdentExpr,
            BoolLiteral,
            StringLiteral,
            QuantityExpr,
            UnitIdent,
            UnitBinaryExpr,
            UnitPowerExpr,
            CallExpr
        ):
            self._dispatch[cls] = getattr(self, f"visit_{cls.__name__}")

    def analyze(self) -> dict[str, DimType]:
        self.visit(self.program)
        return self.symbols

    def visit(self, node):
        handler = self._dispatch.get(type(node))
        if handler is None:
            raise SemanticError(
            f"Unsupported AST node '{type(node).__name__}'",
            getattr(node, "line", None),
            )
        return handler(node)

    # Programs and Statements
    def visit_Program(self, node: Program) -> None:
        for stmt in node.statements:
            self.visit(stmt)

    def visit_AssignStmt(self, node: AssignStmt) -> DimType:
        val_type = self.visit(node.value)
        self.symbols[node.name] = val_type
        return val_type

    def visit_ExprStmt(self, node: ExprStmt) -> DimType:
        return self.visit(node.expr)

    # Literals and Identifiers
    def visit_NumberLiteral(self, node: NumberLiteral) -> DimType:
        return SCALAR_TYPE

    def visit_StringLiteral(self, node: StringLiteral) -> DimType:
        return STRING_TYPE

    def visit_BoolLiteral(self, node: BoolLiteral) -> DimType:
        return BOOL_TYPE

    def visit_IdentExpr(self, node: IdentExpr) -> DimType:
        sym = self.symbols.get(node.name)
        if sym is None:
            raise SemanticError(
                f"Undefined variable '{node.name}'",
                node.line
            )
        return sym

    # Structured Unit AST
    def visit_unit(self, unit_node) -> Dimensions:
        return self.visit(unit_node)

    def visit_UnitIdent(self, node: UnitIdent) -> Dimensions:
        dim = UNIT_TABLE.get(node.name)
        if dim is None:
            raise SemanticError(f"Unknown unit '{node.name}'", node.line)
        return dim

    def visit_UnitBinaryExpr(self, node: UnitBinaryExpr) -> Dimensions:
        left = self.visit_unit(node.left)
        right = self.visit_unit(node.right)
        if node.operator == "*":
            return left + right
        if node.operator == "/":
            return left - right
       
        raise SemanticError(f"Invalid unit operator '{node.operator}'", node.line)

    def visit_UnitPowerExpr(self, node: UnitPowerExpr) -> Dimensions:
        base = self.visit_unit(node.base)
        return base ** node.exponent

    def visit_QuantityExpr(self, node: QuantityExpr) -> DimType:
        unit_dim = self.visit_unit(node.unit)

        # Standalone Unit Literal
        if node.value is None:
            return DimType("unit", unit_dim)

        val_type = self.visit(node.value)
        if val_type.kind != "quantity":
            raise SemanticError(
                f"Cannot attach unit to non-numeric type '{val_type.kind}'",
                node.line,
            )
        # Scalar (Dimensions()) + unit_dim -> unit_dim
        # Existing quantity + unit_dim -> multiplies dimensions
        return DimType("quantity", val_type.dimensions + unit_dim)

    # Unary and Binary Expressions
    def visit_UnaryExpr(self, node: UnaryExpr) -> DimType:
        operand = self.visit(node.operand)
        if operand.kind != "quantity":
            raise SemanticError(
                f"Unary '{node.operator}' requires a numeric quantity, got '{operand.kind}'",
                node.line,
            )
        return operand

    def visit_BinaryExpr(self, node: BinaryExpr) -> DimType:
        left = self.visit(node.left)
        right = self.visit(node.right)
        op = node.operator

        # Equality Checks
        if op in ("==", "!="):
            if left.kind != right.kind:
                raise DimensionMismatchError(
                    f"Cannot compare '{left.kind}' and '{right.kind}'",
                    node.line,
                )

            if left.kind == "quantity" and left.dimensions != right.dimensions:
                raise DimensionMismatchError(
                    f"Cannot compare incompatible dimensions: {left.dimensions} vs {right.dimensions}",
                    node.line,
                )

            return BOOL_TYPE

        # Ordering Checks
        if op in ("<", ">", "<=", ">="):
            if left.kind != "quantity" or right.kind != "quantity":
                raise SemanticError(
                    f"Operator '{op}' requires numeric quantities",
                    node.line,
                )

            if left.dimensions != right.dimensions:
                raise DimensionMismatchError(
                    f"Cannot compare incompatible dimensions: {left.dimensions} vs {right.dimensions}",
                    node.line,
                )

            return BOOL_TYPE

        # Arithmetic Operators
        if left.kind != "quantity" or right.kind != "quantity":
            raise SemanticError(
                f"Operator '{op}' is not supported between '{left.kind}' and '{right.kind}'",
                node.line,
            )

        if op in ("+", "-"):
            if left.dimensions != right.dimensions:
                action = "add" if op == "+" else "subtract"
                raise DimensionMismatchError(
                    f"Cannot {action} incompatible dimensions: {left.dimensions} vs {right.dimensions}",
                    node.line,
                )
            return left

        if op == "*":
            return DimType("quantity", left.dimensions + right.dimensions)

        if op == "/":
            return DimType("quantity", left.dimensions - right.dimensions)

        if op == "**":
            if right.dimensions != DIMENSIONLESS:
                raise DimensionMismatchError(
                    "Exponent must be dimensionless",
                    node.line,
                )

            # Extract constant integer exponent
            exp = self._extract_int_exponent(node.right)
            if exp is not None:
                return DimType("quantity", left.dimensions ** exp)

            if left.dimensions == DIMENSIONLESS:
                return SCALAR_TYPE

            raise SemanticError(
                "Exponent on a dimensional quantity must be a constant integer",
                node.line,
            )
        raise SemanticError(f"Unknown binary operator '{op}'", node.line)

    # Functions
    def visit_CallExpr(self, node: CallExpr) -> DimType:
        if node.callee == "printl":
            if not node.args:
                raise SemanticError("printl() requires at least 1 argument", node.line)
            for arg  in node.args:
                arg_type = self.visit(arg)
                if arg_type.kind == "unit":
                    raise SemanticError("Cannot print a standalone unit type", arg.line)
                self.expr_types[id(arg)] = arg_type
            return SCALAR_TYPE
        raise SemanticError(f"Undefined function '{node.callee}'", node.line)



    def _extract_int_exponent(self, expr) -> int | None:
        if isinstance(expr, NumberLiteral) and isinstance(expr.value, int):
            return expr.value
        if isinstance(expr, UnaryExpr) and isinstance(expr.operand, NumberLiteral) and isinstance(expr.operand.value, int):
            return -expr.operand.value if expr.operator == "-" else expr.operand.value
        return None


if __name__ == "__main__":
    from lexer import tokenize
    from parser import Parser

    code = """
    g = 9.80665 <m / s ** 2>
    mass = 2.5 <kg>
    v0 = 45.0 <m / s>
    t = 3.2 <s>

    y = v0 * t - 0.5 * g * t ** 2
    pe = mass * g * y
    ke = 0.5 * mass * v0 ** 2
    total_e = pe + ke
    ok = total_e >= 2500.0 <kg * m ** 2 / s ** 2>
    """

    ast = Parser(tokenize(code)).parse()
    symbols = SemanticAnalyzer(ast).analyze()
    for name, sym in symbols.items():
        print(f"{name:10} -> {sym.kind} | {sym.dimensions}")