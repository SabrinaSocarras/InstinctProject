import unittest

from src.language.interpreter import Interpreter
from src.language.parser import Parser
from src.language.tokenizer import Tokenizer
from src.utils.fake_world import FakeWorld, FakeCreature


#ejecuta "resultado = <expresion>" y devuelve el valor guardado
def evaluate(expression):
    text = ("creature Bot\nfaction robots\nhealth 50\nvision 3\nlifespan 100\nstart:\n"
            + "result = " + expression + "\nwait(1)\n")
    program = Parser(Tokenizer(text).tokenize()).parse()
    program.check_semantic()
    interpreter = Interpreter()
    creature = FakeCreature()
    interpreter.execute_turn(creature, program, FakeWorld())
    return interpreter.get_state(creature).variables["result"]


class ExpressionsTest(unittest.TestCase):

    def test_arithmetic_and_precedence(self):
        self.assertEqual(evaluate("2 + 3 * 4"), 14)
        self.assertEqual(evaluate("(2 + 3) * 4"), 20)
        self.assertEqual(evaluate("7 / 2"), 3)        # division entera
        self.assertEqual(evaluate("7 % 3"), 1)
        self.assertEqual(evaluate("-7"), -7)

    def test_comparisons_give_0_or_1(self):
        self.assertEqual(evaluate("3 < 5"), 1)
        self.assertEqual(evaluate("3 >= 5"), 0)
        self.assertEqual(evaluate('"a" == "a"'), 1)
        self.assertEqual(evaluate('"a" != "b"'), 1)

    def test_logic(self):
        self.assertEqual(evaluate("1 and 0"), 0)
        self.assertEqual(evaluate("1 or 0"), 1)
        self.assertEqual(evaluate("not 0"), 1)
        self.assertEqual(evaluate("not 5"), 0)
        self.assertEqual(evaluate('not ""'), 1)       # el texto vacio es falso
        self.assertEqual(evaluate('"x" and 3'), 1)    # los logicos aceptan cualquier tipo

    def test_mixing_types_is_error(self):
        with self.assertRaises(Exception):
            evaluate('"a" + 1')

    def test_order_with_text_is_error(self):
        with self.assertRaises(Exception):
            evaluate('"a" < "b"')

    def test_division_by_zero_is_error(self):
        with self.assertRaises(Exception):
            evaluate("1 / 0")

    def test_see_and_name(self):
        self.assertEqual(evaluate("see(0, 0)"), 0)        # el mundo falso devuelve GROUND
        self.assertEqual(evaluate("name(0, 0)"), "Grass")


if __name__ == "__main__":
    unittest.main()
