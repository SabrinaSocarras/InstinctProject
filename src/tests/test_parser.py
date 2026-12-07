import unittest

from src.language.errors import InstinctError
from src.language.parser import Parser
from src.language.tokenizer import Tokenizer


def compile_text(text):
    program = Parser(Tokenizer(text).tokenize()).parse()
    program.check_semantic()
    return program


def header(health=50, vision=3, lifespan=100):
    return ("creature Bot\nfaction robots\nhealth " + str(health) + "\nvision " + str(vision)
            + "\nlifespan " + str(lifespan) + "\nstart:\n")


class HeaderTest(unittest.TestCase):

    def test_valid_header(self):
        program = compile_text(header() + "wait(1)\n")
        self.assertEqual(program.header["creature"], "Bot")
        self.assertEqual(program.header["health"], 50)

    def test_keys_in_any_order(self):
        text = "creature Bot\nlifespan 100\nvision 3\nhealth 50\nfaction robots\nstart:\nwait(1)\n"
        self.assertEqual(compile_text(text).header["faction"], "robots")

    def test_health_must_be_positive(self):
        with self.assertRaises(InstinctError) as ctx:
            compile_text(header(health=0) + "wait(1)\n")
        self.assertEqual(ctx.exception.line, 3)

    def test_vision_at_least_one(self):
        with self.assertRaises(InstinctError):
            compile_text(header(vision=0) + "wait(1)\n")
        compile_text(header(vision=1) + "wait(1)\n")   # 1 si vale

    def test_lifespan_must_be_positive(self):
        with self.assertRaises(InstinctError):
            compile_text(header(lifespan=0) + "wait(1)\n")

    def test_missing_key(self):
        with self.assertRaises(InstinctError):
            compile_text("creature Bot\nfaction robots\nhealth 5\nvision 1\nstart:\nwait(1)\n")

    def test_missing_start(self):
        with self.assertRaises(InstinctError):
            compile_text("creature Bot\nfaction robots\nhealth 5\nvision 1\nlifespan 5\n")


class BodyTest(unittest.TestCase):

    def test_not_compiles(self):
        compile_text(header() + "if not 0 goto start\nwait(1)\n")

    def test_unknown_label(self):
        with self.assertRaises(InstinctError):
            compile_text(header() + "goto nowhere\n")

    def test_duplicate_label(self):
        with self.assertRaises(InstinctError):
            compile_text(header() + "a:\na:\nwait(1)\n")

    def test_unknown_action(self):
        with self.assertRaises(InstinctError):
            compile_text(header() + "fly(1)\n")

    def test_wrong_number_of_arguments(self):
        with self.assertRaises(InstinctError):
            compile_text(header() + "move(1, 0)\n")

    def test_assign_to_perception(self):
        with self.assertRaises(InstinctError):
            compile_text(header() + "health = 3\n")

    def test_our_robots_compile(self):
        for name in ("pulse", "titan", "vita"):
            with open("assets/creatures/" + name + ".ins", encoding="utf-8") as f:
                compile_text(f.read())

    def test_professor_examples_compile(self):
        for name in ("dwarf", "ent", "hobbit", "uruk"):
            with open("assets/creatures/" + name + ".ins", encoding="utf-8") as f:
                compile_text(f.read())


if __name__ == "__main__":
    unittest.main()
