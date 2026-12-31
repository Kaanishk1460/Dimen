class Token:
    def __init__(self, type, value, line, column):
        self.type = type
        self.value = value
        self.line = line
        self.column = column








def lexer(code: str):
    
    pos = 0
    tokens = []
    end = len(code)
    while True:
        if pos >= end:
            break
        
    