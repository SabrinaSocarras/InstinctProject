from abc import ABC, abstractmethod
from .errors import SemanticError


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


# --- Sentencias -----------------------------------------------------

class Label(ASTNode):
    def __init__(self, name, line=0):
        self.name = name
        self.line = line

    def __repr__(self):
        return f"Label({self.name!r})"

    def check_semantic(self, context):
        pass  # la duplicación ya la detecta parse_body


class Goto(ASTNode):
    def __init__(self, target, line=0):
        self.target = target
        self.line = line

    def __repr__(self):
        return f"Goto({self.target!r})"

    def check_semantic(self, context):
        pass  # se implementa en la siguiente fase


class If(ASTNode):
    def __init__(self, condition, target, line=0):
        self.condition = condition
        self.target = target
        self.line = line

    def __repr__(self):
        return f"If({self.condition!r}, goto {self.target!r})"

    def check_semantic(self, context):
        self.condition.check_semantic(context)
        # comprobar self.target en context.labels → fase siguiente


class Assign(ASTNode):
    def __init__(self, name, value, line=0):
        self.name = name
        self.value = value
        self.line = line

    def __repr__(self):
        return f"Assign({self.name!r} = {self.value!r})"

    def check_semantic(self, context):
        self.value.check_semantic(context)
        # comprobar que self.name no es percepción/constante → fase siguiente


class ActionCall(ASTNode):
    def __init__(self, name, args, line=0):
        self.name = name
        self.args = args
        self.line = line

    def __repr__(self):
        return f"ActionCall({self.name!r}, {self.args!r})"

    def check_semantic(self, context):
        for arg in self.args:
            arg.check_semantic(context)
        # comprobar que self.name está en ACTIONS y la aridad → fase siguiente


# --- Expresiones ----------------------------------------------------

class Literal(ASTNode):
    def __init__(self, value, line=0):
        self.value = value
        self.line = line

    def __repr__(self):
        return f"Literal({self.value!r})"

    def check_semantic(self, context):
        pass  # un literal siempre es válido


class Variable(ASTNode):
    def __init__(self, name, line=0):
        self.name = name
        self.line = line

    def __repr__(self):
        return f"Variable({self.name!r})"

    def check_semantic(self, context):
        pass  # se implementa en la siguiente fase


class BinaryOp(ASTNode):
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


class UnaryOp(ASTNode):
    def __init__(self, op, operand, line=0):
        self.op = op
        self.operand = operand
        self.line = line

    def __repr__(self):
        return f"UnaryOp({self.op!r}, {self.operand!r})"

    def check_semantic(self, context):
        self.operand.check_semantic(context)


class FunctionCall(ASTNode):
    def __init__(self, name, args, line=0):
        self.name = name
        self.args = args
        self.line = line

    def __repr__(self):
        return f"FunctionCall({self.name!r}, {self.args!r})"

    def check_semantic(self, context):
        for arg in self.args:
            arg.check_semantic(context)
        # comprobar que self.name está en FUNCTIONS y la aridad → fase siguiente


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