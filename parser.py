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
        NEWLINE = TokenType.NEWLINE
        while self.tok.type == NEWLINE:
            self.advance()

    def parse(self):
        statements = []
        append = statements.append

        self.skip_newlines()
        while self.tok.type != TokenType.EOF:
            stmt = self.parse_statement()
            statements.append(stmt)
            self.skip_newlines()
        return Program(statements=statements)


    def parse_statement(self):
        if self.tok.type == "IDENT" and self.peek().type == TokenType.EQUALS:
            name_tok = self.advance()  # Skip the identifier
            self.advance()  # Skip the assignment operator
            value = self.parse_expression()
            return AssignStmt(name=name_tok.value, value=value, line=name_tok.line)

        line = self.tok.line
        expr = self.parse_expression()
        return ExprStmt(expr=expr, line=line)

    def parse_expression(self):
        return self.parse_expression()

    def parse_comparision(self):
        left = self.parse_additive()


    def parse_additive(self):
        left = self.parse_multiplicative()

    def parse_multiplicative(self):
        left = self.parse_power()

    def parse_power(self):
        base = self.parse_unary()

    def parse_unary(self):
        if self.tok.value in UNARY_OPS:
            op_tok = self.advance()
            operand = self.parse_unary()
            return UnaryExpr(op=op_tok, operand=operand)
        return self.parse_primary()

    def parse_primary(self):
        tok = self.tok
        t = tok.type

        if t == TokenType.NUMBER:
            self.advance()
            return NumberLiteral(value=tok.value, line=tok.line)

        if t == TokenType.IDENT:
            self.advance()
            return IdentExpr(name=tok.value, line=tok.line)

        if t == TokenType.TRUE:
            self.advance()
            return BoolLiteral(value=True)

        if t == TokenType.FALSE:
            self.advance()
            return BoolLiteral(value=False)

        if t == TokenType.STRING:
            self.advance()
            return StringLiteral(value=tok.value, line=tok.line)

        if t == TokenType.LPAREN:
            self.advance()
            expr = self.parse_expression()