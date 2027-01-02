from dataclasses import dataclass
from enum import IntEnum, auto

class TokenType(IntEnum):
    INT_LIT = auto()
    FLOAT_LIT = auto()
    BOOL_LIT = auto()
    STR_LIT = auto()
    IDENT = auto()
    NULL = auto()
    NEWLINE = auto()
    EOF = auto()

    # Delimiters
    LPAREN = auto()
    RPAREN = auto()
    LBRACE = auto()
    RBRACE = auto()
    LSQUARE = auto()
    RSQUARE = auto()

    # Punctuations
    COMMA = auto()
    DOT = auto()
    SEMICOLON = auto()
    COLON = auto()

    # Single Chars
    LT = auto()
    GT = auto()
    PLUS = auto()
    MINUS = auto()
    ASTERISK = auto()
    SLASH = auto()
    BACKSLASH = auto()
    MODULO = auto()
    EQUAL = auto()
    AMPERSAND = auto()
    PIPE = auto()
    DOLLAR = auto()
    CARET = auto()
    AT = auto()

    # Double Chars
    DOUBLE_EQ = auto()
    NOT_EQ = auto()
    LT_EQ = auto()
    GT_EQ = auto()
    DOUBLE_STAR = auto()
    ARROW = auto()

    # Reserved
    IF = auto()
    ELIF = auto()
    ELSE = auto()
    FOR = auto()
    WHILE = auto()
    BREAK = auto()
    CONTINUE = auto()
    IN = auto()
    IMPORT = auto()
    FUNC = auto()
    RETURN = auto()
    RAW = auto()
    PARALLEL = auto()
    COMPTIME = auto()
    STR = auto()
    BOOL = auto()
    AND = auto()
    OR = auto()
    NOT = auto()
    LET = auto()
    VAR = auto()


SINGLE_CHARACTER_LOOKUP = {
    '(': TokenType.LPAREN,
    ')': TokenType.RPAREN,
    '{': TokenType.LBRACE,
    '}': TokenType.RBRACE,
    '[': TokenType.LSQUARE,
    ']': TokenType.RSQUARE,
    ',': TokenType.COMMA,
    '.': TokenType.DOT,
    ';': TokenType.SEMICOLON,
    ':': TokenType.COLON,
    '<': TokenType.LT,
    '>': TokenType.GT,
    '+': TokenType.PLUS,
    '-': TokenType.MINUS,
    '*': TokenType.ASTERISK,
    '/': TokenType.SLASH,
    '\\': TokenType.BACKSLASH,
    '%': TokenType.MODULO,
    '=': TokenType.EQUAL,
    '&': TokenType.AMPERSAND,
    '|': TokenType.PIPE,
    '$': TokenType.DOLLAR,
    '^': TokenType.CARET,
    '@': TokenType.AT
}
DOUBLE_CHAR_LOOKUP = {
    '==': TokenType.DOUBLE_EQ,
    '!=': TokenType.NOT_EQ,
    '<=': TokenType.LT_EQ,
    '>=': TokenType.GT_EQ,
    '**': TokenType.DOUBLE_STAR,
    '->': TokenType.ARROW
}
RESERVED = {
    'if': TokenType.IF,
    'elif': TokenType.ELIF,
    'else': TokenType.ELSE,
    'for': TokenType.FOR,
    'while': TokenType.WHILE,
    'break': TokenType.BREAK,
    'continue': TokenType.CONTINUE,
    'in': TokenType.IN,
    'import': TokenType.IMPORT,
    'fn': TokenType.FUNC,
    'return': TokenType.RETURN,
    'raw': TokenType.RAW,
    'parallel': TokenType.PARALLEL,
    'comptime': TokenType.COMPTIME,
    'str': TokenType.STR,
    'bool': TokenType.BOOL,
    'true': TokenType.BOOL_LIT,
    'false': TokenType.BOOL_LIT,
    'and': TokenType.AND,
    'or': TokenType.OR,
    'not': TokenType.NOT,
    'let': TokenType.LET,
    'var': TokenType.VAR
}