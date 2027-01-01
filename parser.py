from dataclasses import dataclass, field
from lexer import Token
from lexer import TokenType
from ast_nodes import *
from errors import ParserError


# --- Pre-allocated Operator Sets for Fast Lookup ---
COMPARISON_OPS = frozenset((
    TokenType.EQEQ,
    TokenType.NOTEQ,
    TokenType.LT,
    TokenType.LTEQ,
    TokenType.GT,
    TokenType.GTEQ,
))
ADDITIVE_OPS = frozenset((TokenType.PLUS, TokenType.MINUS))
MULTIPLICATIVE_OPS = frozenset((TokenType.STAR, TokenType.SLASH))
UNARY_OPS = frozenset((TokenType.PLUS, TokenType.MINUS))

UNIT_MUL_OPS = frozenset((TokenType.STAR, TokenType.SLASH))
UNIT_BODY_TOKENS = frozenset((
    TokenType.IDENT,
    TokenType.STAR,
    TokenType.SLASH,
    TokenType.DOUBLESTAR,
    TokenType.NUMBER,
    TokenType.MINUS,
    TokenType.LPAREN,
    TokenType.RPAREN,
))

STMT_END_TOKENS = frozenset((
    TokenType.NEWLINE,
    TokenType.SEMICOLON,
    TokenType.EOF,
))
STMT_SEP = (TokenType.NEWLINE, TokenType.SEMICOLON)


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
        nxt = self.pos + 1
        if nxt < self._len:
            self.pos = nxt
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

    def expect(self, token_type: TokenType, message: str):
        if self.tok.type == token_type:
            return self.advance()
        raise ParserError(message, self.tok.line)

    def skip_newlines(self):
        while self.tok.type in STMT_SEP:
            self.advance()

    def parse(self):
        statements = []
        append = statements.append
        EOF = TokenType.EOF

        self.skip_newlines()
        while self.tok.type != EOF:
            stmt = self.parse_statement()
            append(stmt)
            if self.tok.type not in STMT_END_TOKENS:
                raise ParserError(f"Expected newline or ';' after statement, got {self.tok.value!r}", self.tok.line)
            self.skip_newlines()
        return Program(statements=statements)


    def parse_statement(self):
        if self.tok.type == TokenType.IDENT and self.peek().type == TokenType.EQUALS:
            name_tok = self.advance()  # Skip the identifier
            self.advance()  # Skip the assignment operator
            value = self.parse_expression()
            return AssignStmt(name=name_tok.value, value=value, line=name_tok.line)

        line = self.tok.line
        expr = self.parse_expression()
        return ExprStmt(expr=expr, line=line)

    def parse_expression(self):
        return self.parse_comparison()

    def parse_comparison(self):
        left = self.parse_additive()
        while self.tok.type in COMPARISON_OPS:
            op_tok = self.advance()
            right = self.parse_additive()
            left = BinaryExpr(left=left, operator=op_tok.value, right=right, line=op_tok.line)
        return left


    def parse_additive(self):
        left = self.parse_multiplicative()
        while self.tok.type in ADDITIVE_OPS:
            op_tok = self.advance()
            right = self.parse_multiplicative()
            left = BinaryExpr(left=left, operator=op_tok.value, right=right, line=op_tok.line)
        return left

    def parse_multiplicative(self):
        left = self.parse_unary()
        while self.tok.type in MULTIPLICATIVE_OPS:
            op_tok = self.advance()
            right = self.parse_unary()
            left = BinaryExpr(left=left, operator=op_tok.value, right=right, line=op_tok.line)
        return left

    def parse_unary(self):
        if self.tok.type in UNARY_OPS:
            op_tok = self.advance()
            operand = self.parse_unary()
            return UnaryExpr(operator=op_tok.value, operand=operand, line=op_tok.line)
        return self.parse_power()
    def parse_power(self):
        base = self.parse_primary()
        if self.tok.type == TokenType.DOUBLESTAR:
            op_tok = self.advance()
            exponent = self.parse_unary()
            return BinaryExpr(left=base, operator=op_tok.value, right=exponent, line=op_tok.line)
        return base


    def parse_primary(self):
        tok = self.tok
        t = tok.type

        if t == TokenType.NUMBER:
            self.advance()
            return self._maybe_attach_unit(NumberLiteral(value=tok.value, line=tok.line), tok.line)

        if t == TokenType.IDENT:
            self.advance()
            if self.tok.type == TokenType.LPAREN:
                self.advance()
                args = []
                if self.tok.type != TokenType.RPAREN:
                    args.append(self.parse_expression())
                    while self.tok.type == TokenType.COMMA:
                        self.advance()
                        args.append(self.parse_expression())
                self.expect(TokenType.RPAREN, "Expected ')' after arguments")
                node = CallExpr(callee=tok.value, args=args, line=tok.line)
            else:
                node = IdentExpr(name=tok.value, line=tok.line)
            return self._maybe_attach_unit(node, tok.line)

        if t == TokenType.TRUE:
            self.advance()
            return BoolLiteral(value=True, line=tok.line)

        if t == TokenType.FALSE:
            self.advance()
            return BoolLiteral(value=False, line=tok.line)

        if t == TokenType.STRING:
            self.advance()
            return StringLiteral(value=tok.value, line=tok.line)

        if t == TokenType.LPAREN:
            self.advance()
            expr = self.parse_expression()
            self.expect(TokenType.RPAREN, "Expected ')'")
            return self._maybe_attach_unit(expr, tok.line)
        
        if t == TokenType.LT and self._is_unit_attachments():
            unit_ast = self.parse_unit()
            return QuantityExpr(value=None, unit=unit_ast, line=tok.line)
        raise ParserError(f"Unexpected token {tok.value!r}", tok.line)

    # Units

    def _is_unit_attachments(self) -> bool:
        if self.tok.type != TokenType.LT:
            return False
        idx = self.pos + 1
        length = self._len
        tokens = self.tokens
        if idx >= self._len or tokens[idx].type not in (TokenType.IDENT, TokenType.LPAREN):
            return False

        while idx < length:
            t = tokens[idx].type
            if t == TokenType.GT:
                return True
            if t not in UNIT_BODY_TOKENS:
                return False
            idx += 1
        return False

    def _maybe_attach_unit(self, node, line: int):
        if self._is_unit_attachments():
            unit_ast = self.parse_unit()
            return QuantityExpr(value=node, unit=unit_ast, line=line)
        return node

    def parse_unit(self):
        self.advance()
        unit_expr = self.parse_unit_mul()
        self.expect(TokenType.GT, "Expected '>' in unit expression")
        return unit_expr

    def parse_unit_mul(self):
        left = self.parse_unit_pow()
        while self.tok.type in UNIT_MUL_OPS:
            op_tok = self.advance()
            right = self.parse_unit_pow()
            left = UnitBinaryExpr(left=left, operator=op_tok.value, right=right, line=op_tok.line)
        return left

    def parse_unit_pow(self):
        base = self.parse_unit_primary()
        if self.tok.type == TokenType.DOUBLESTAR:
            op_tok = self.advance()
            sign = 1
            if self.tok.type == TokenType.MINUS:
                self.advance()
                sign = -1
            exp_tok = self.expect(TokenType.NUMBER, "Expected integer exponent in unit")
            if not isinstance(exp_tok.value, int):
                raise ParserError("Unit exponent must be an integer", exp_tok.line)
            return UnitPowerExpr(base=base, exponent=sign * exp_tok.value, line=op_tok.line)
        return base

    def parse_unit_primary(self):
        tok = self.tok
        if tok.type == TokenType.IDENT:
            self.advance()
            return UnitIdent(name=tok.value, line=tok.line)

        if tok.type == TokenType.LPAREN:
            self.advance()
            expr = self.parse_unit_mul()
            self.expect(TokenType.RPAREN, "Expected ')' in unit expression")
            return expr
        raise ParserError(f"Expected unit identifier, got {tok.value!r}", tok.line)


if __name__ == "__main__":
    from lexer import tokenize

    code = """
## ==========================================
## Projectile Motion & Energy Calculation
## ==========================================

label = "Ballistic Trajectory Analysis"
is_vacuum = true

## 1. Fundamental Constants & Initial Conditions
g = 9.80665 <m / s ** 2>
mass = 2.5 <kg>
v0 = 45.0 <m / s>
x0 = 0.0 <m>
y0 = 12.5 <m>

## Velocity components (using precomputed trig ratios for 30 degrees)
cos_30 = 0.866025
sin_30 = 0.5
vx = v0 * cos_30
vy = v0 * sin_30

## 2. Kinematics at t = 3.2 seconds
t = 3.2 <s>
x = x0 + vx * t
y = y0 + vy * t - 0.5 * g * t ** 2

## Current vertical velocity & speed squared
vy_now = vy - g * t
speed_sq = vx ** 2 + vy_now ** 2

## 3. Energy & Force Analysis
kinetic_energy = 0.5 * mass * speed_sq
potential_energy = mass * g * y
total_energy = kinetic_energy + potential_energy

## Dynamic pressure check: 0.5 * rho * v^2  ->  <kg / m ** 3> * <m ** 2 / s ** 2>
air_density = 1.225 <kg / m ** 3>
drag_q = 0.5 * air_density * speed_sq

## 4. Unit attachment on variables & grouped expressions
raw_distance = 1500
scaled_distance = raw_distance <m>
momentum_mag = (mass * v0) <N*s>

## 5. Dimensional & Safety Checks
is_above_ground = y > 0.0 <m>
within_range = x <= 200.0 <m>
energy_conserved = total_energy >= 2500.0 <kg * m ** 2 / s ** 2>
not_stationary = speed_sq != 0.0 <m ** 2 / s ** 2>

## Negative exponents & inverted units
frequency = 50.0 <s ** -1>
period = 1.0 / frequency

"""

    tokens = tokenize(code)
    ast = Parser(tokens).parse()
    for stmt in ast.statements:
        print(stmt)