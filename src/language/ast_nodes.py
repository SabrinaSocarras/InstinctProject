class Label:
    def __init__(self, name):
        self.name = name

    def __repr__(self):
        return f"Label({self.name!r})"


class Goto:
    def __init__(self, target):
        self.target = target

    def __repr__(self):
        return f"Goto({self.target!r})"


class If:
    def __init__(self, condition, target):
        self.condition = condition
        self.target = target

    def __repr__(self):
        return f"If({self.condition!r}, goto {self.target!r})"


class Assign:
    def __init__(self, name, value):
        self.name = name
        self.value = value

    def __repr__(self):
        return f"Assign({self.name!r} = {self.value!r})"


class ActionCall:
    def __init__(self, name, args):
        self.name = name
        self.args = args

    def __repr__(self):
        return f"ActionCall({self.name!r}, {self.args!r})"


class Literal:
    def __init__(self, value):
        self.value = value

    def __repr__(self):
        return f"Literal({self.value!r})"


class Variable:
    def __init__(self, name):
        self.name = name

    def __repr__(self):
        return f"Variable({self.name!r})"


class BinaryOp:
    def __init__(self, op, left, right):
        self.op = op
        self.left = left
        self.right = right

    def __repr__(self):
        return f"BinaryOp({self.op!r}, {self.left!r}, {self.right!r})"


class UnaryOp:
    def __init__(self, op, operand):
        self.op = op
        self.operand = operand

    def __repr__(self):
        return f"UnaryOp({self.op!r}, {self.operand!r})"


class FunctionCall:
    def __init__(self, name, args):
        self.name = name
        self.args = args

    def __repr__(self):
        return f"FunctionCall({self.name!r}, {self.args!r})"


class Program:
    def __init__(self, header, body, labels):
        self.header = header
        self.body = body
        self.labels = labels

    def __repr__(self):
        return f"Program(header={self.header!r}, body={self.body!r}, labels={self.labels!r})"