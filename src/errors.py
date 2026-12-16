
class ConfigError(Exception):
    def __init__(self, message: str, line: int = None, col: int = None):
        self.line = line
        self.col = col
        if line is not None and col is not None:
            super().__init__(
                f"Error at line {line}, col {col}: {message}"
            )
        elif line is not None:
            super().__init__(f"Error at line {line}: {message}")
        else:
            super().__init__(message)