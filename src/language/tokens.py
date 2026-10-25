from enum import Enum , auto

class Token:

    def __init__(self , type , value , line , column):
        self.type = type
        self.value = value
        self.line = line
        self.column = column

    def __repr__(self):
        return f"Token: {self.type.name} , {self.value!r} , L: {self.line} , C:{self.column}"

    def __eq__(self, other ):

        if not isinstance(other , Token):
            return NotImplemented

        return (self.type == other.type and self.value == other.value
                and self.line == other.line and self.column == other.column)
        
    def __hash__(self):
        return hash((self.type , self.value, self.line , self.column))
    

class TokenType(Enum):

    #Literales 
    INT = auto()
    STRING = auto()

    #Identificadores
    IDENT = auto()

    #Keywords
    IF = auto()
    GOTO = auto()
    AND = auto()
    OR = auto()
    NOT = auto()

    #Puntuacion
    LPAREN = auto()
    RPAREN = auto()
    COMMA = auto()
    COLON = auto()

    #Asignacion
    EQUALS = auto()

    #Operadores Aritmeticos
    PLUS = auto()
    MINUS = auto()
    STAR = auto()
    SLASH = auto()
    PERCENT = auto()

    #Operadores de Comparacion
    LT = auto()
    LE = auto()
    GT = auto()
    GE = auto()
    EQ = auto()
    NE = auto()

    #Estructura de flujo
    NEWLINE = auto()
    EOF = auto()


KEYWORDS = {
    "if" : TokenType.IF,
    "goto" : TokenType.GOTO,
    "or" : TokenType.OR,
    "and" : TokenType.AND,
    "not" : TokenType.NOT
}

SINGLE_CHAR = {
    "(": TokenType.LPAREN,
    ")": TokenType.RPAREN,
    ",": TokenType.COMMA,
    ":": TokenType.COLON,
    "+": TokenType.PLUS,
    "-": TokenType.MINUS,
    "*": TokenType.STAR,
    "/": TokenType.SLASH,
    "%": TokenType.PERCENT,
}
