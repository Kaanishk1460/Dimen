class DimenError(Exception):
    def __init__(self, message, line=None):
        self.message = message
        self.line = line
        super().__init__(self.__str__())

    def __str__(self):
        if self.line is not None:
            return f"[Line {self.line}] {self.__class__.__name__}: {self.message}"
        return f"{self.__class__.__name__}: {self.message}"

class LexerError(DimenError):
    def __init__(self, message, line=None):
        super().__init__(message, line)

class ParserError(DimenError):
    def __init__(self, message, line=None):
        super().__init__(message, line)
class DimensionMismatchError(DimenError):
    def __init__(self, message, line=None):
        super().__init__(message, line)