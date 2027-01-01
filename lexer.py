from dataclasses import dataclass
from errors import LexerError
from enum import IntEnum, auto

class TokenType(IntEnum):

    # Literals & special tokens
    NUMBER = auto()
    STRING = auto()
    IDENT = auto()
    NEWLINE = auto()
    EOF = auto()

    # Single char tokens
    MINUS = auto()
    PLUS = auto()
    STAR = auto()
    SLASH = auto()
    EQUALS = auto()
    LPAREN = auto()
    RPAREN = auto()
    LBRACE = auto()
    RBRACE = auto()
    LBRACKET = auto()
    RBRACKET = auto()
    COMMA = auto()
    SEMICOLON = auto()
    COLON = auto()
    AMPERSAND = auto()
    PIPE = auto()
    LT = auto()
    GT = auto()
    BANG = auto()

    # Double char tokens
    EQEQ = auto()
    NOTEQ = auto()
    LTEQ = auto()
    GTEQ = auto()
    ANDAND = auto()
    OROR = auto()
    DOUBLESTAR = auto()

    #Reserved keywords
    IMPORT = auto()
    RANGE = auto()
    FOR = auto()
    IN = auto()
    IF = auto()
    ELSE = auto()
    WHILE = auto()
    FN = auto()
    RETURN = auto()
    PASS = auto()
    GLOBAL = auto()
    TRY = auto()
    CATCH = auto()
    THROW = auto()
    TRUE = auto()
    FALSE = auto()
    NULL = auto()
    BREAK = auto()
    CLASS = auto()
    USE = auto()

@dataclass(slots=True)
class Token:
    type: TokenType
    value: object
    line: int


SINGLE_CHAR_TOKENS = {
    "+": TokenType.PLUS,
    "-": TokenType.MINUS,
    "*": TokenType.STAR,
    "/": TokenType.SLASH,
    "=": TokenType.EQUALS,
    "(": TokenType.LPAREN,
    ")": TokenType.RPAREN,
    "{": TokenType.LBRACE,
    "}": TokenType.RBRACE,
    "[": TokenType.LBRACKET,
    "]": TokenType.RBRACKET,
    ",": TokenType.COMMA,
    ";": TokenType.SEMICOLON,
    ":": TokenType.COLON,
    "&": TokenType.AMPERSAND,
    "|": TokenType.PIPE,
    "<": TokenType.LT,
    ">": TokenType.GT,
    "!": TokenType.BANG,
}


DOUBLE_CHAR_TOKENS = {
    "==": TokenType.EQEQ,
    "!=": TokenType.NOTEQ,
    "<=": TokenType.LTEQ,
    ">=": TokenType.GTEQ,
    "&&": TokenType.ANDAND,
    "||": TokenType.OROR,
    "**": TokenType.DOUBLESTAR,
}


RESERVED_KEYWORDS = {
    "import" : TokenType.IMPORT,
    "range" : TokenType.RANGE,
    "for" : TokenType.FOR,
    "in" : TokenType.IN,
    "if" : TokenType.IF,
    "else" : TokenType.ELSE,
    "while" : TokenType.WHILE,
    "fn": TokenType.FN,
    "return": TokenType.RETURN,
    "pass": TokenType.PASS,
    "global": TokenType.GLOBAL,
    "try": TokenType.TRY,
    "catch": TokenType.CATCH,
    "throw": TokenType.THROW,
    "true": TokenType.TRUE,
    "false": TokenType.FALSE,
    "null": TokenType.NULL,
    "break": TokenType.BREAK,
    "class": TokenType.CLASS,
    "use": TokenType.USE,
}

ESCAPES = {
                "n": "\n",
                "t": "\t",
                "r": "\r",
                "\"": "\"",
                "'": "'",
                "\\": "\\",
            }

def tokenize(code: str):
    
    pos = 0
    line = 1
    tokens = []
    end = len(code)

    append = tokens.append

    while pos < end:
        ch = code[pos]

        # Remove Horizontal whitespace
        if ch in (" ", "\t", "\r"):
            pos += 1
            continue

        # Track newlines
        if ch == "\n":
            append(Token(TokenType.NEWLINE, None, line))
            line += 1
            pos += 1
            continue

        # Remove comments
        if ch == "#":
            if pos + 1 < end and code[pos + 1] == "#":
                while pos < end and code[pos] != "\n":
                    pos += 1
                continue
            raise LexerError('Unexpected character "#" in code.', line)

        # Handle digits and decimal points
        if ch.isdigit():
            start = pos

            while pos < end and code[pos].isdigit():
                pos += 1

            has_dot = False
            if pos < end and code[pos] == ".":
                if pos + 1 >= end or not code[pos + 1].isdigit():
                    raise LexerError("Invalid number format.", line)

                has_dot = True
                pos += 1

                while pos < end and code[pos].isdigit():
                    pos += 1
                if pos < end and code[pos] == ".":
                    raise LexerError("Invalid number format: multiple decimal points.", line)
            raw = code[start:pos]
            number = float(raw) if has_dot else int(raw)

            append(Token(TokenType.NUMBER, number, line))
            continue

        if ch in ("\"", "'"):
            quote = ch
            pos += 1
            characters = []

            while pos < end and code[pos] != quote:
                if code[pos] == "\n":
                    raise LexerError("Unterminated string literal.", line)

                if code[pos] == "\\":
                    pos += 1
                    if pos >= end:
                        raise LexerError("Unterminated escape sequence.", line)

                    escaped = code[pos]
                    if escaped not in ESCAPES:
                        raise LexerError(
                            f"Unknown escape sequence '\\{escaped}'.",
                            line,
                        )

                    characters.append(ESCAPES[escaped])
                    pos += 1
                    continue

                characters.append(code[pos])
                pos += 1

            if pos >= end:
                raise LexerError("Unterminated string literal.", line)

            raw = "".join(characters)
            append(Token(TokenType.STRING, raw, line))
            pos += 1
            continue
        # Identifiers / Unit names / words
        if ch.isalpha() or ch == "_":
            start = pos
            while pos < end and (code[pos].isalnum() or code[pos] == "_"):
                pos += 1
            raw = code[start:pos]

            append(Token(RESERVED_KEYWORDS.get(raw, TokenType.IDENT), raw, line))
            continue


        # Handle single-character tokens
        if ch in SINGLE_CHAR_TOKENS:
            # Check for double-character tokens
            if pos + 1 < end:
                two_char = code[pos:pos + 2]
                if two_char in DOUBLE_CHAR_TOKENS:
                    append(Token(DOUBLE_CHAR_TOKENS[two_char], two_char, line))
                    pos += 2
                    continue
            append(Token(SINGLE_CHAR_TOKENS[ch], ch, line))
            pos += 1
            continue

        raise LexerError(f"Unexpected character {ch!r} in code.", line)

    append(Token(TokenType.EOF, None, line))
    return tokens

if __name__ == "__main__":
    code = """
    ## This is a comment
    x = 42 m

    y = 3.14 m
    z = x + y
    """
    tokens = tokenize(code)
    for token in tokens:
        print(token)