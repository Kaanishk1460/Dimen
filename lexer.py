from dataclasses import dataclass
from errors import LexerError
@dataclass
class Token:
    type: str
    value: object
    line: int


SINGLE_CHAR_TOKENS = {
    "+": "PLUS",
    "-": "MINUS",
    "*": "STAR",
    "/": "SLASH",
    "=": "EQUALS",
    "(": "LPAREN",
    ")": "RPAREN",
    "{": "LBRACE",
    "}": "RBRACE",
    "[": "LBRACKET",
    "]": "RBRACKET",
    ",": "COMMA",
    ";": "SEMICOLON",
    ":": "COLON",
    "&": "AMPERSAND",
    "|": "PIPE",
    "<": "LT",
    ">": "GT",
    "!": "BANG",
}


DOUBLE_CHAR_TOKENS = {
    "==": "EQEQ",
    "!=": "NOTEQ",
    "<=": "LTEQ",
    ">=": "GTEQ",
    "&&": "ANDAND",
    "||": "OROR",
    "**": "DOUBLESTAR",
}

RESERVED_KEYWORDS = {
    "import" : "IMPORT",
    "range" : "RANGE",
    "for" : "FOR",
    "in" : "IN",
    "if" : "IF",
    "else" : "ELSE",
    "while" : "WHILE",
    "fn": "FN",
    "return": "RETURN",
    "pass": "PASS",
    "global": "GLOBAL",
    "try": "TRY",
    "catch": "CATCH",
    "throw": "THROW",
    "true": "TRUE",
    "false": "FALSE",
    "null": "NULL",
    "break": "BREAK",
    "class": "CLASS",
    "use": "USE",
}

def tokenize(code: str):
    
    pos = 0
    line = 1
    tokens = []
    end = len(code)
    while pos < end:
        ch = code[pos]

        # Remove Horizontal whitespace
        if ch in (" ", "\t", "\r"):
            pos += 1
            continue

        # Track newlines
        if ch == "\n":
            tokens.append(Token("NEWLINE", None, line))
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

            tokens.append(Token("NUMBER", number, line))
            continue

        if ch in ("\"", "'"):
            quote = ch
            pos += 1
            characters = []
            escapes = {
                "n": "\n",
                "t": "\t",
                "r": "\r",
                "\"": "\"",
                "'": "'",
                "\\": "\\",
            }

            while pos < end and code[pos] != quote:
                if code[pos] == "\n":
                    raise LexerError("Unterminated string literal.", line)

                if code[pos] == "\\":
                    pos += 1
                    if pos >= end:
                        raise LexerError("Unterminated escape sequence.", line)

                    escaped = code[pos]
                    if escaped not in escapes:
                        raise LexerError(
                            f"Unknown escape sequence '\\{escaped}'.",
                            line,
                        )

                    characters.append(escapes[escaped])
                    pos += 1
                    continue

                characters.append(code[pos])
                pos += 1

            if pos >= end:
                raise LexerError("Unterminated string literal.", line)

            raw = "".join(characters)
            tokens.append(Token("STRING", raw, line))
            pos += 1
            continue
        # Identifiers / Unit names / words
        if ch.isalpha() or ch == "_":
            start = pos
            while pos < end and (code[pos].isalnum() or code[pos] == "_"):
                pos += 1
            raw = code[start:pos]

            if raw in RESERVED_KEYWORDS:
                tokens.append(Token(RESERVED_KEYWORDS[raw], raw, line))
            else:
                tokens.append(Token("IDENT", raw, line))
            continue


        # Handle single-character tokens
        if ch in SINGLE_CHAR_TOKENS:
            # Check for double-character tokens
            if pos + 1 < end:
                two_char = code[pos:pos + 2]
                if two_char in DOUBLE_CHAR_TOKENS:
                    tokens.append(Token(DOUBLE_CHAR_TOKENS[two_char], two_char, line))
                    pos += 2
                    continue
            tokens.append(Token(SINGLE_CHAR_TOKENS[ch], ch, line))
            pos += 1
            continue

        raise LexerError(f"Unexpected character {ch!r} in code.", line)

    tokens.append(Token("EOF", None, line))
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