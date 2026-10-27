from .tokens import Token , TokenType
from .errors import SyntaxError


class Parser:

    def __init__(self , tokens):
        self.tokens = tokens
        self.pos = 0


    def peek(self , offset = 0):
        i = self.pos + offset
        return self.tokens[i] if i < len(self.tokens) else None

    def advance(self):
        actualToken = self.tokens[self.pos]
        self.pos += 1
        return actualToken

    def check(self, token_type):
        t = self.peek()
        return t is not None and t.type == token_type


    def match(self, token_type):
        if self.check(token_type):
            self.advance()
            return True
        return False

    def expect(self , token_type):
        if self.check(token_type):
            return self.advance()

        t = self.peek()
        if(t is None):
            raise SyntaxError(f"Se esperaba {token_type.name} , se llego al final" , 0)

        raise SyntaxError(f"Se esperaba {token_type.name} , se encontro {t.type.name}" , t.line)

    def parse(self):
        if(not self.tokens):
            raise SyntaxError("Lista de tokens vacia" , 0)

        while not self.check(TokenType.EOF):
            self.advance()

        return None
