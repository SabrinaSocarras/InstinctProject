from .tokens import Token , TokenType
from .errors import SyntaxError , SemanticError
from . import ast_nodes 
from . import actions

OP_STRING = {
    TokenType.PLUS:    "+",
    TokenType.MINUS:   "-",
    TokenType.STAR:    "*",
    TokenType.SLASH:   "/",
    TokenType.PERCENT: "%",
    TokenType.LT:      "<",
    TokenType.LE:      "<=",
    TokenType.GT:      ">",
    TokenType.GE:      ">=",
    TokenType.EQ:      "==",
    TokenType.NE:      "!=",
    TokenType.AND:     "and",
    TokenType.OR:      "or"
}


class Parser:

    def __init__(self , tokens):
        self.tokens = tokens
        self.pos = 0

    #HELPERS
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

    def is_at_start_label(self):
        return (
            self.check(TokenType.IDENT)
            and self.peek().value == "start"
            and self.peek(1) is not None
            and self.peek(1).type == TokenType.COLON
        )
    #PARSEAR CABECERA
    def parse_header(self):
        header = {}
        #comprobar que el .ins comienza con creature -> name 
        t0 = self.expect(TokenType.IDENT)
        if(t0.value != "creature"): raise SyntaxError(f"Se esperaba 'creature' y se encontro '{t0.value}'" , t0.line)

        name = self.expect(TokenType.IDENT)
        header["creature"] = name.value
        self.expect(TokenType.NEWLINE)

        while not self.is_at_start_label():
            if(self.check(TokenType.EOF)):
                raise SyntaxError("Falta la etiqueta 'start:'" , self.peek().line) 

            key = self.expect(TokenType.IDENT)
            if(key.value in header): raise SyntaxError(f"Clave duplicada '{key.value}'" , key.line)
            
            if(key.value == "faction"):
                val = self.expect(TokenType.IDENT)
                header["faction"] = val.value

            elif(key.value in ("vision" , "lifespan" , "health")):
                val = self.expect(TokenType.INT)
                #valores validos (seccion 2.2): health > 0, vision >= 1, lifespan > 0
                if(key.value == "vision" and val.value < 1):
                    raise SyntaxError("'vision' debe ser mayor o igual que 1" , val.line)
                if(key.value != "vision" and val.value <= 0):
                    raise SyntaxError(f"'{key.value}' debe ser mayor que 0" , val.line)
                header[key.value] = val.value

            else:
                raise SyntaxError(f"Clave desconocida {key.value}" , key.line)

            self.expect(TokenType.NEWLINE)

        for required in ("creature", "faction", "health", "vision", "lifespan"):
            if(required not in header):
                raise SyntaxError(f"Falta la clave '{required}'" , self.peek().line)

        return header
    
    #PARSEAR CUERPO
    def parse_body(self):
        body = []
        labels = {}
        
        while not self.check(TokenType.EOF):
            start_line = self.peek().line
            sentence = self.parse_sentence()
            if(isinstance(sentence , ast_nodes.Label)):
                if(sentence.name in labels):
                    raise SyntaxError(f"Etiqueta duplicada: '{sentence.name}'" , start_line)
                labels[sentence.name] = len(body)
            body.append(sentence)
        return (body , labels)

    def parse_sentence(self):
        #Ident seguido de Colon
        if(self.check(TokenType.IDENT) and self.peek(1) is not None and self.peek(1).type == TokenType.COLON):
            return self.parse_label()

        #GOTO
        if(self.check(TokenType.GOTO)):
            return self.parse_goto()
        #IF
        if(self.check(TokenType.IF)):
            return self.parse_if()

        #Asig
        if(self.check(TokenType.IDENT) and self.peek(1) is not None and self.peek(1).type == TokenType.EQUALS):
            return self.parse_assign()

        #Acciones
        if(self.check(TokenType.IDENT) and self.peek(1) is not None and self.peek(1).type == TokenType.LPAREN):
            return self.parse_action()

        #Errores
        t = self.peek()
        if t is None:
            raise SyntaxError("Se esperaba una sentencia, se llegó al final", 0)
        raise SyntaxError(f"Se esperaba una sentencia, se encontró {t.type.name}", t.line)

    def parse_label(self):
        name = self.expect(TokenType.IDENT)
        self.expect(TokenType.COLON)
        self.expect(TokenType.NEWLINE)
        return ast_nodes.Label(name.value , name.line)

    def parse_goto(self):
        goto_token = self.expect(TokenType.GOTO)
        target = self.expect(TokenType.IDENT).value
        self.expect(TokenType.NEWLINE)
        return ast_nodes.Goto(target , goto_token.line)

    def parse_if(self):
        if_token = self.expect(TokenType.IF)
        condition = self.parse_expression()
        self.expect(TokenType.GOTO)
        target = self.expect(TokenType.IDENT).value
        self.expect(TokenType.NEWLINE)
        return ast_nodes.If(condition , target , if_token.line)
    

    def parse_assign(self):
        name_token = self.expect(TokenType.IDENT)
        self.expect(TokenType.EQUALS)
        value = self.parse_expression()
        self.expect(TokenType.NEWLINE)
        return ast_nodes.Assign(name_token.value , value , name_token.line)
    

    def parse_action(self):
        name_token = self.expect(TokenType.IDENT)
        name = name_token.value
        self.expect(TokenType.LPAREN)
        args = []
        if(not self.check(TokenType.RPAREN)):
            args.append(self.parse_expression())
            while self.match(TokenType.COMMA):
                args.append(self.parse_expression())
        self.expect(TokenType.RPAREN)
        self.expect(TokenType.NEWLINE)

        if(name not in actions.ACTIONS_REGISTRY):
            raise SemanticError(f"Accion Desconocida" , name_token.line)

        action_class = actions.ACTIONS_REGISTRY[name]
        return action_class(args,name_token.line)
    
        
     


    #PARSEAR EXPRESIONES
    def parse_expression(self):
        return self.parse_or()

    def parse_or(self):
        left = self.parse_and()

        while self.check(TokenType.OR):
            op_token = self.advance()
            op_str = OP_STRING[op_token.type]
            right = self.parse_and()
            left = ast_nodes.BinaryOp(op_str , left , right , op_token.line)

        return left

    def parse_and(self):
        left = self.parse_comparison()
        while self.check(TokenType.AND):
            op_token = self.advance()
            op_str = OP_STRING[op_token.type]
            right = self.parse_comparison()
            left = ast_nodes.BinaryOp(op_str , left , right , op_token.line)
        return left

    def parse_comparison(self):
        left = self.parse_additive()
        while self.check(TokenType.LT) or self.check(TokenType.LE) or self.check(TokenType.GT) or self.check(TokenType.GE)or self.check(TokenType.EQ) or self.check(TokenType.NE):
            op_token = self.advance()
            op_str = OP_STRING[op_token.type]
            right = self.parse_additive()
            left = ast_nodes.BinaryOp(op_str , left , right , op_token.line)
        return left



    def parse_additive(self):
        left = self.parse_multiplicative()
        while self.check(TokenType.PLUS) or self.check(TokenType.MINUS):
            op_token = self.advance()
            op_str = OP_STRING[op_token.type]
            right = self.parse_multiplicative()
            left = ast_nodes.BinaryOp(op_str , left , right , op_token.line)

        return left

    def parse_multiplicative(self):
        left = self.parse_unary()
        while self.check(TokenType.STAR) or self.check(TokenType.SLASH) or self.check(TokenType.PERCENT):
            op_token = self.advance()
            op_str = OP_STRING[op_token.type]
            right = self.parse_unary()
            left = ast_nodes.BinaryOp(op_str ,left , right , op_token.line)

        return left    


    def parse_unary(self):
        if(self.check(TokenType.MINUS)):
            op_token = self.advance()
            operand = self.parse_unary()
            return ast_nodes.UnaryOp("-" , operand , op_token.line)

        if(self.check(TokenType.NOT)):
            op_token = self.advance()
            operand = self.parse_unary()
            return ast_nodes.UnaryOp("not" , operand , op_token.line)

        return self.parse_primary()

    

    def parse_primary(self):
        #INT
        if(self.check(TokenType.INT)):
            token = self.advance()
            return ast_nodes.Literal(token.value , token.line)
     
        #String
        if(self.check(TokenType.STRING)):
            token = self.advance()
            return ast_nodes.Literal(token.value , token.line)

        #Llamada de variable
        if(self.check(TokenType.IDENT) 
           and self.peek(1) is not None and self.peek(1).type == TokenType.LPAREN):

            name = self.advance()
            self.expect(TokenType.LPAREN)

            args = []
            if(not self.check(TokenType.RPAREN)):
                args.append(self.parse_expression())
                while self.match(TokenType.COMMA):
                    args.append(self.parse_expression())

            self.expect(TokenType.RPAREN)
            return ast_nodes.FunctionCall(name.value , args , name.line)
        #Variable
        if(self.check(TokenType.IDENT)):
            token = self.advance()
            return ast_nodes.Variable(token.value , token.line)

        #Parentesis Izquierdo
        if(self.check(TokenType.LPAREN)):
            self.advance()
            expression = self.parse_expression()
            self.expect(TokenType.RPAREN)
            return expression

        t = self.peek()
        if(t is None):
            raise SyntaxError("Se esperaba una expresión, se llegó al final", 0)

        raise SyntaxError(f"Se esperaba una expresión, se encontró {t.type.name}", t.line)


    def parse(self):
        if(not self.tokens):
            raise SyntaxError("Lista de tokens vacia" , 0)

        header = self.parse_header()
        body,labels = self.parse_body()
        self.expect(TokenType.EOF)

        return ast_nodes.Program(header , body , labels)
