from .errors import InstinctRuntimeError
from .ast_nodes import Program

class ExecutionState:
    def __init__(self):
        self.pc = 0
        self.variables = {}

        self.sleeping = 0
        self.lines_executed = 0

class Interpreter:
    def __init__(self):
        self.states = {}    #dic ID de criatura -> ExecutionState

    def get_state(self , creature):
        if(creature not in self.states):
            self.states[creature.id] = ExecutionState()
        
        return self.states[creature.id]

    def execute_turn(self , creature , program , world):
        state = self.get_state(creature)
        pass 