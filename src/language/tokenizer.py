from tokens import Token , TokenType , KEYWORDS
from errors import LexicalError


class Tokenizer:


    def __init__(self , source):
        self.source  = source
        self.pos = 0
        self.line = 1
        self.column = 1
        self.tokens = []
        self.line_has_content = False


    def peek(self , offset = 0):

        i = self.pos + offset
        return self.source[i] if i < len(self.source) else ""

    def advance(self):
        ch = self.source[self.pos]
        self.pos += 1

        if(ch == "\n"):
            self.line += 1
            self.column = 1

        else:
            self.column += 1

        return ch


    def match(self , expected):
        if(self.peek() == expected):
            self.advance()
            return True
        
        else:
            return False


    def tokenize(self):

        while self.pos < len(self.source):
            ch = self.peek()

            # Caso 1: espacio, tab o retorno de carro 
            if ch in (" ", "\t", "\r"):
                self.advance()
                continue

            # Caso 2: Salto de linea 
            if(ch == "\n"):
                if(self.line_has_content):
                    self.tokens.append(Token(TokenType.NEWLINE , None , self.line , self.column))
                    self.line_has_content = False

                self.advance()
                continue

            if(ch == "#"):
                while self.peek() != "\n" and self.peek() != "":
                    self.advance()

                continue

            #DIGITS
            if(ch.isdigit()):
                start_line = self.line
                start_column = self.column
                candidate = ""

                while self.peek().isdigit():
                    candidate += self.advance()

                value = int(candidate)
                self.tokens.append(Token(TokenType.INT , value , start_line , start_column))
                self.line_has_content = True
                continue


            #IDENT - KEYWORDS    
            if(ch.isalpha) or ch == "_":
                start_line = self.line
                start_column = self.column
                candidate = ""
                while self.peek().isalnum() or self.peek() == "_":
                    candidate += self.advance()

                if(candidate in KEYWORDS):
                    self.tokens.append(Token(KEYWORDS[candidate] , None , start_line , start_column))


                else:
                    self.tokens.append(Token(TokenType.IDENT , candidate , start_line , start_column))

                self.line_has_content = True
                continue

            #caso aun sin implementar 
            raise LexicalError(f"Caracter Inesperado : {ch!r}" , self.line)
        


        if(self.line_has_content):
            self.tokens.append(Token(TokenType.NEWLINE , None , self.line , self.column))

        self.tokens.append(Token(TokenType.EOF , None , self.line , self.column))
        
        return self.tokens

        

if __name__ == "__main__":
    tokenizer1 = Tokenizer("abc123")
    print(tokenizer1.tokenize())    


                



        