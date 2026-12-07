import unittest

from src.language.interpreter import Interpreter
from src.language.parser import Parser
from src.language.tokenizer import Tokenizer
from src.utils.fake_world import FakeWorld, FakeCreature


def compile_body(body):
    text = "creature Bot\nfaction robots\nhealth 50\nvision 3\nlifespan 100\nstart:\n" + body
    program = Parser(Tokenizer(text).tokenize()).parse()
    program.check_semantic()
    return program


class NumberArgumentsTest(unittest.TestCase):

    def run_one_turn(self, body):
        program = compile_body(body)
        Interpreter().execute_turn(FakeCreature(), program, FakeWorld())

    def test_text_in_move_is_runtime_error_with_line(self):
        with self.assertRaises(Exception) as ctx:
            self.run_one_turn('move(1, 0, "rapido")\n')
        self.assertEqual(ctx.exception.line, 7)

    def test_text_in_wait(self):
        with self.assertRaises(Exception) as ctx:
            self.run_one_turn('wait("a")\n')
        self.assertEqual(ctx.exception.line, 7)

    def test_say_and_roar_accept_numbers(self):
        program = compile_body("say(5)\nroar(7)\n")
        world = FakeWorld()
        Interpreter().execute_turn(FakeCreature(), program, world)
        self.assertEqual(world.says, [5])
        self.assertEqual(world.roars, [7])


class TurnTest(unittest.TestCase):

    def test_end_of_file_ends_the_turn(self):
        #sin acciones: start, a = 1 y se acaba el archivo -> termina el turno
        program = compile_body("a = 1\n")
        interpreter = Interpreter()
        creature = FakeCreature()
        interpreter.execute_turn(creature, program, FakeWorld())
        state = interpreter.get_state(creature)
        self.assertEqual(state.lines_executed, 2)
        self.assertEqual(state.pc, 0)

    def test_next_turn_starts_again_from_start(self):
        program = compile_body("move(1, 0, 1)\n")
        interpreter = Interpreter()
        creature = FakeCreature()
        world = FakeWorld()
        interpreter.execute_turn(creature, program, world)
        interpreter.execute_turn(creature, program, world)
        self.assertEqual(world.actions, [("move", 1, 0, 1), ("move", 1, 0, 1)])

    def test_100_lines_without_action(self):
        program = compile_body("a = 1\ngoto start\n")
        interpreter = Interpreter()
        creature = FakeCreature()
        interpreter.execute_turn(creature, program, FakeWorld())
        self.assertEqual(interpreter.get_state(creature).lines_executed, 100)

    def test_say_does_not_end_turn(self):
        program = compile_body('say("hola")\nmove(1, 0, 1)\n')
        world = FakeWorld()
        Interpreter().execute_turn(FakeCreature(), program, world)
        self.assertEqual(world.actions, [("say", "hola"), ("move", 1, 0, 1)])

    def test_wait_sleeps_n_minus_1_turns(self):
        program = compile_body("wait(3)\nmove(1, 0, 1)\n")
        interpreter = Interpreter()
        creature = FakeCreature()
        world = FakeWorld()
        for i in range(3):
            interpreter.execute_turn(creature, program, world)
        self.assertEqual(world.actions, [])        # turno 1 wait, turnos 2 y 3 dormida
        interpreter.execute_turn(creature, program, world)
        self.assertEqual(world.actions, [("move", 1, 0, 1)])


if __name__ == "__main__":
    unittest.main()
