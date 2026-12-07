from .ast_nodes import Program
from .tokenizer import Tokenizer
from .parser import Parser
from src.utils.interfaces import InterpreterInterface


class ExecutionState:
    def __init__(self):
        self.pc = 0
        self.variables = {}
        self.sleeping = 0
        self.lines_executed = 0


class Interpreter(InterpreterInterface):

    def __init__(self):
        self.states = {}    # dict: creature.id → ExecutionState

    def get_state(self, creature):
        if creature.id not in self.states:              # ✅ .id
            self.states[creature.id] = ExecutionState()
        return self.states[creature.id]

    def compile(self, path):
        with open(path, encoding="utf-8") as f:
            src = f.read()
        tokens = Tokenizer(src).tokenize()
        program = Parser(tokens).parse()
        program.check_semantic()
        return program

    def execute_turn(self, creature, program, world):
        state = self.get_state(creature)

        
        if state.sleeping > 0:
            state.sleeping -= 1
            return                                      

       
        if len(program.body) == 0:
            return

        
        state.lines_executed = 0                        

        
        #si en el turno anterior la ultima linea del archivo fue una accion, se empieza desde start:
        if state.pc >= len(program.body):
            state.pc = 0

        while state.lines_executed < 100:
            sentence = program.body[state.pc]
            state.lines_executed += 1

            consumed = sentence.execute(world, creature, state, program)

            if consumed:
                return

            #llego al final del archivo sin hacer ninguna accion: el turno termina
            #y en el proximo continua desde start: (seccion 2.7, punto 6)
            if state.pc >= len(program.body):
                state.pc = 0
                return

