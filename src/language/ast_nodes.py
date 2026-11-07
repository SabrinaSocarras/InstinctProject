from abc import ABC, abstractmethod
from .errors import SemanticError , InstinctRuntimeError
from .catalog import PERCEPTIONS , CONSTANTS , ACTIONS , FUNCTIONS


class ValidationContext:
    """Contexto que se pasa a check_semantic durante la validación."""

    def __init__(self, labels, species_name=""):
        self.labels = labels            # dict: nombre_etiqueta → índice en body
        self.species_name = species_name


class ASTNode(ABC):
    """Base abstracta de todos los nodos del AST."""

    @abstractmethod
    def check_semantic(self, context):
        ...

class ExpressionNode(ASTNode):
    @abstractmethod
    def evaluate(self , state , world , creature):
        ...

class StatementNode(ASTNode):
    @abstractmethod
    def execute(self,world,creature,state,program):
        ...
        


# --- Sentencias -----------------------------------------------------

class Label(StatementNode):
    def __init__(self, name, line=0):
        self.name = name
        self.line = line

    def __repr__(self):
        return f"Label({self.name!r})"

    def check_semantic(self, context):
        pass  # la duplicación ya la detecta parse_body

    def execute(self, world, creature, state, program):
        state.pc += 1
        return False  # un label no hace nada , no consume turno


class Goto(StatementNode):
    def __init__(self, target, line=0):
        self.target = target
        self.line = line

    def __repr__(self):
        return f"Goto({self.target!r})"

    def check_semantic(self, context):
        if(self.target not in context.labels):
            raise SemanticError(f"Etiqueta desconocida: '{self.target}'" , self.line)

    def execute(self, world, creature, state, program):
        state.pc = program.labels[self.target]
        return False


class If(StatementNode):
    def __init__(self, condition, target, line=0):
        self.condition = condition
        self.target = target
        self.line = line

    def __repr__(self):
        return f"If({self.condition!r}, goto {self.target!r})"

    def check_semantic(self, context):
        self.condition.check_semantic(context)
        if(self.target not in context.labels):
            raise SemanticError(f"Etiqueta Desconocida '{self.target}'" , self.line)

    def execute(self, world, creature, state, program):
        condition_value = self.condition.evaluate(state,world,creature)
        if(condition_value):
            state.pc = program.labels[self.target]
        else:
            state.pc += 1

        return False
    

class Assign(StatementNode):
    def __init__(self, name, value, line=0):
        self.name = name
        self.value = value
        self.line = line

    def __repr__(self):
        return f"Assign({self.name!r} = {self.value!r})"

    def check_semantic(self, context):
        self.value.check_semantic(context)
        if(self.name in PERCEPTIONS):
            raise SemanticError(f"No se puede asignar a la percepcion '{self.name}'" , self.line)

        if(self.name in CONSTANTS):
            raise SemanticError(f"No se puede asignar a la constante '{self.name}'" , self.line)

            

    def execute(self, world, creature, state, program):
        value = self.value.evaluate(state,world,creature)
        state.variables[self.name] = value
        state.pc += 1
        return False
        
class ActionCall(StatementNode):
    def __init__(self, name, args, line=0):
        self.name = name
        self.args = args
        self.line = line

    def __repr__(self):
        return f"ActionCall({self.name!r}, {self.args!r})"

    def check_semantic(self, context):
        if(self.name not in ACTIONS):
            raise SemanticError(f"Accion desconocida '{self.name}'", self.line)

        expected = ACTIONS[self.name]
        if(len(self.args) != expected):
            raise SemanticError(f" '{self.name}' espera {expected} argumentos , se encontraron {len(self.args)}" , self.line)

        for arg in self.args:
            arg.check_semantic(context)

        for arg in self.args:
            arg.check_semantic(context)

        


# --- Expresiones ----------------------------------------------------

class Literal(ExpressionNode):
    def __init__(self, value, line=0):
        self.value = value
        self.line = line

    def __repr__(self):
        return f"Literal({self.value!r})"

    def check_semantic(self, context):
        pass

    def evaluate(self, state, world, creature):
        return self.value


class Variable(ExpressionNode):
    def __init__(self, name, line=0):
        self.name = name
        self.line = line

    def __repr__(self):
        return f"Variable({self.name!r})"

    def check_semantic(self, context):
        pass

    def evaluate(self, state, world, creature):
        if(self.name in state.variables):
            return state.variables[self.name]
        if(self.name in CONSTANTS):
            return CONSTANTS[self.name]
        if(self.name in PERCEPTIONS):
            return world.get_perception(creature , self.name)

        raise InstinctRuntimeError(f"Variable '{self.name}'leida antes de asignarse" , self.line)
    

class BinaryOp(ExpressionNode):
    def __init__(self, op, left, right, line=0):
        self.op = op
        self.left = left
        self.right = right
        self.line = line

    def __repr__(self):
        return f"BinaryOp({self.op!r}, {self.left!r}, {self.right!r})"

    def check_semantic(self, context):
        self.left.check_semantic(context)
        self.right.check_semantic(context)

    def evaluate(self, state, world, creature):
        left = self.left.evaluate(state,world,creature)
        right = self.right.evaluate(state,world,creature)

        if(self.op == "and"):
            return 1 if left and right else 0

        if(self.op == "or"):
            return 1 if left or right else 0

        #operaciones con textos
        if(isinstance(left , str) or isinstance(right , str)):
            if(type(left) != type(right)):
                raise InstinctRuntimeError(f"No se pueden mezclar tipos en '{self.op}'", self.line) 

            if(self.op == "=="):
                return 1 if left == right else 0

            if(self.op == "!="):
                return 1 if left != right else 0

            raise InstinctRuntimeError(f"'{self.op}' operador invalido para texto",self.line)

        #numericas
        if self.op == "+": return left + right
        if self.op == "-": return left - right
        if self.op == "*": return left * right
        if self.op == "/":
            if right == 0:
                raise InstinctRuntimeError("División por cero", self.line)
            return left // right
        if self.op == "%":
            if right == 0:
                raise InstinctRuntimeError("Módulo por cero", self.line)
            return left % right
        if self.op == "<": return 1 if left < right else 0
        if self.op == "<=": return 1 if left <= right else 0
        if self.op == ">": return 1 if left > right else 0
        if self.op == ">=": return 1 if left >= right else 0
        if self.op == "==": return 1 if left == right else 0
        if self.op == "!=": return 1 if left != right else 0

        raise InstinctRuntimeError(f"Operador desconocido: '{self.op}'", self.line)


class UnaryOp(ExpressionNode):
    def __init__(self, op, operand, line=0):
        self.op = op
        self.operand = operand
        self.line = line

    def __repr__(self):
        return f"UnaryOp({self.op!r}, {self.operand!r})"

    def check_semantic(self, context):
        self.operand.check_semantic(context)

    def evaluate(self, state, world, creature):
        operand = self.operand.evaluate(state , world , creature)

        if self.op == "-":
            if not isinstance(operand, int):
                raise InstinctRuntimeError(
                    "El operador '-' unario solo acepta números", self.line
                )
            return -operand

        if self.op == "not":
            return 1 if not operand else 0

        raise InstinctRuntimeError(f"Operador unario desconocido: '{self.op}'", self.line)


class FunctionCall(ExpressionNode):
    def __init__(self, name, args, line=0):
        self.name = name
        self.args = args
        self.line = line

    def __repr__(self):
        return f"FunctionCall({self.name!r}, {self.args!r})"

    def check_semantic(self, context):
        if(self.name not in FUNCTIONS):
            raise SemanticError(f"Funcion desconocida '{self.name}'" , self.line)

        expected = FUNCTIONS[self.name]
        if(len(self.args) != expected):
            raise SemanticError(f"'{self.name}' espera {expected} argumentos , se encontraron {len(self.args)}" , self.line)

        for arg in self.args:
            arg.check_semantic(context)

    def evaluate(self, state, world, creature):
        args = [arg.evaluate(state,world,creature) for arg in self.args]

        if(self.name == "see"):
            return world.see(creature,args[0],args[1])
        if(self.name == "name"):
            return world.name_at(creature,args[0],args[1])

        raise InstinctRuntimeError(f"Función desconocida: '{self.name}'", self.line)


# --- Programa -------------------------------------------------------

class Program(ASTNode):
    def __init__(self, header, body, labels):
        self.header = header
        self.body = body
        self.labels = labels
        self.line = 1

    def __repr__(self):
        return f"Program(header={self.header!r}, body={self.body!r}, labels={self.labels!r})"

    def check_semantic(self, context=None):
        if context is None:
            context = ValidationContext(
                labels=self.labels,
                species_name=self.header.get("creature", ""),
            )
        for sentence in self.body:
            sentence.check_semantic(context)