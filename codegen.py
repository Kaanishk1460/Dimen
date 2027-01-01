from dataclasses import dataclass, field
import subprocess
import tempfile
from pathlib import Path
from errors import CodeGenError
from ast_nodes import *
from analyzer import DimType

C_TYPE_MAP = {
    "quantity": "double",
    "bool": "bool",
    "string": "const char*",
}

@dataclass(slots=True)
class CCodeGenerator:
    program: Program
    symbols: dict[str, DimType]
    _declared: set[str] = field(init=False, default_factory=set)
    _dispatch: dict[type, callable] = field(init=False, default_factory=dict)
    _uses_pow: bool = field(init=False, default=False)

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
        ):
            self._dispatch[cls] = getattr(self, f"gen_{cls.__name__}")

    def generate(self) -> str:
        body_lines = self.gen(self.program)

        headers = ["#include <stdio.h>", "#include <stdbool.h>"]
        if self._uses_pow:
            headers.append("#include <math.h>")

        header_block = "\n".join(headers)
        indented_body = "\n".join(f"    {line}" for line in body_lines)

        return (
            f"{header_block}\n\n"
            f"int main(void) {{\n"
            f"{indented_body}\n"
            f"    return 0;\n"
            f"}}\n"
        )

    def gen(self, node):
        handler = self._dispatch.get(type(node))
        if handler is None:
            raise CodeGenError(
                f"Unsupported AST node '{type(node).__name__}'",
                getattr(node, "line", None),
            )
        return handler(node)

    # Program and Statements
    def gen_Program(self, node: Program) -> list[str]:
        lines = []
        for stmt in node.statements:
            lines.append(self.gen(stmt))
        return lines

    def gen_AssignStmt(self, node: AssignStmt) -> str:
        expr_c = self.gen(node.value)
        name = node.name

        if name not in self._declared:
            self._declared.add(name)
            sym = self.symbols[name]
            c_type = C_TYPE_MAP.get(sym.kind)
            if c_type is None:
                raise CodeGenError(f"Cannot declare C variable for type '{sym.kind}'", node.line)
            return f"{c_type} {name} = {expr_c};"

        return f"{name} = {expr_c};"

    def gen_ExprStmt(self, node: ExprStmt) -> str:
        expr_c = self.gen(node.expr)
        return f"(void)({expr_c});"

    # Literals and Identifiers
    def gen_NumberLiteral(self, node: NumberLiteral) -> str:
        return repr(node.value)

    def gen_BoolLiteral(self, node: BoolLiteral) -> str:
        return  "true" if node.value else "false"

    def gen_StringLiteral(self, node: StringLiteral) -> str:
        escaped = (
            node.value.replace("\\", "\\\\")
            .replace('"', '\\"')
            .replace("\n", "\\n")
            .replace("\t", "\\t")
            .replace("\r", "\\r")
        )
        return f'"{escaped}"'

    def gen_IdentExpr(self, node: IdentExpr) -> str:
        return node.name

    # Strip Units at Codegen
    def gen_QuantityExpr(self, node: QuantityExpr) -> str:
        if node.value is None:
            return "1.0"
        return self.gen(node.value)

    # Unary and binary expressions
    def gen_UnaryExpr(self, node: UnaryExpr) -> str:
        operand_c = self.gen(node.operand)
        return f"({node.operator}{operand_c})"

    def gen_BinaryExpr(self, node: BinaryExpr) -> str:
        left_c = self.gen(node.left)
        right_c = self.gen(node.right)
        op = node.operator

        if op == "**":
            # Fast inline multiplication for small integer exponents (2 or 3)
            if isinstance(node.right, NumberLiteral) and isinstance(node.right.value, int):
                exp = node.right.value
                if exp == 2:
                    return f"(({left_c}) * ({left_c}))"
                if exp == 3:
                    return f"(({left_c}) * ({left_c}) * ({left_c}))"
            self._uses_pow = True
            return f"pow({left_c}, {right_c})"
        return f"({left_c} {op} {right_c})"

def compile_and_run(c_source: str) -> str:
    """Writes C code to a temp file, compiles with gcc -O2, and runs it."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        c_file = tmp_path / "out.c"
        exe_file = tmp_path / "out"
        c_file.write_text(c_source, encoding="utf-8")

        subprocess.run(
            ["gcc", "-O2", "-Wall", str(c_file), "-lm", "-o", str(exe_file)],
            check=True,
        )
        result = subprocess.run([str(exe_file)], capture_output=True, text=True, check=True)
        return result.stdout

if __name__ == "__main__":
    from lexer import tokenize
    from parser import Parser
    from analyzer import SemanticAnalyzer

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
    c_code = CCodeGenerator(ast, symbols).generate()

    print("--- Generated C Code ---")
    print(c_code)
    compile_and_run(c_code)
    print("Compiled and ran with gcc cleanly!")

