class LexicalError(Exception):
    def __int__(self , message , line):
        super().__init__(f"Line {line}: {message}")
        self.message = message
        self.line = line