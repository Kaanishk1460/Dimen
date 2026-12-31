from dataclasses import dataclass

@dataclass
class Token:
    type: str
    value: str
    line: int
    column: int


SINGLE_CHAR_TOKENS = {
    "+": "PLUS",
    "-": "MINUS",
    "*": "STAR",
    "/": "SLASH",
    "=": "EQUALS",
    "(": "LPAREN",
    ")": "RPAREN",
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
            line += 1
            pos += 1
            continue

        # Remove comments
        if ch == "#":
            while pos < end and code[pos] != "\n":
                pos += 1
                line += 1
            continue

        # Handle digits and decimal points
        if ch.isdigit():
            start = pos
            has_dot = False
            while pos < end and (code[pos].isdigit() or (code[pos] == "." and not has_dot)):
                if code[pos] == ".":
                    has_dot = True
                pos += 1
            raw = code[start:pos]
            number = float(raw) if has_dot else int(raw)

            tokens.append(Token("NUMBER", number, line))
            continue

        # Identifiers / Unit names / words
        if ch.isalpha() or ch == "_":
            start = pos
            while pos < end and (code[pos].isalnum() or code[pos] == "_"):
                pos += 1
            raw = code[start:pos]
            tokens.append(Token("IDENT", raw, line))
            continue


        # Handle single-character tokens
        if ch in SINGLE_CHAR_TOKENS:
            tokens.append(Token(SINGLE_CHAR_TOKENS[ch], ch, line))
            pos += 1
            continue

        raise SyntaxError(f"Unexpected character '{ch!r}' at line {line}")

    tokens.append(Token("EOF", None, line))
    return tokens