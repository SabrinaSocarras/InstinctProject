import unittest

from src.language.parser import Parser
from src.language.tokenizer import Tokenizer
from src.utils.interfaces import NONE, GROUND, OBJECT, ALLY, ENEMY
from src.world.catalog import ElementCatalog, MapSpec
from src.world.elements import TerrainSpec, ObjectSpec
from src.world.simulator import Simulator
from src.world.world import World


#compila un programa pequeno escrito aqui mismo
def make_program(body, name="Bug", faction="bugs", health=50, vision=3, lifespan=100):
    text = ("creature " + name + "\nfaction " + faction + "\nhealth " + str(health)
            + "\nvision " + str(vision) + "\nlifespan " + str(lifespan) + "\nstart:\n" + body)
    program = Parser(Tokenizer(text).tokenize()).parse()
    program.check_semantic()
    return program


#mundo de 5x5 con una roca en (4, 0)
def make_world(rows=None):
    if rows is None:
        rows = ["....#",
                ".....",
                ".....",
                ".....",
                "....."]
    catalog = ElementCatalog()
    catalog.add_terrain(TerrainSpec("Grass", ".", 100, 2))
    catalog.add_object(ObjectSpec("Rock", "#", 100))
    return World(MapSpec("Test", rows), catalog, seed=1)


WAIT = make_program("wait(1)\n")
ENEMY_WAIT = make_program("wait(1)\n", name="Enemy", faction="others")


class PlacementTest(unittest.TestCase):

    def test_add_and_remove(self):
        world = make_world()
        bug = world.add_creature(WAIT, 1, 1)
        self.assertIs(world.get_cell(1, 1).get_creature(), bug)
        world.remove_creature(bug)
        self.assertTrue(world.get_cell(1, 1).is_empty())
        self.assertEqual(world.creatures, [])
        self.assertFalse(bug.alive)

    def test_cannot_place_on_rock_or_creature_or_outside(self):
        world = make_world()
        world.add_creature(WAIT, 0, 0)
        with self.assertRaises(ValueError):
            world.add_creature(WAIT, 4, 0)
        with self.assertRaises(ValueError):
            world.add_creature(WAIT, 0, 0)
        with self.assertRaises(ValueError):
            world.add_creature(WAIT, 9, 9)


class MoveTest(unittest.TestCase):

    def test_moves_several_cells(self):
        world = make_world()
        bug = world.add_creature(WAIT, 0, 2)
        world.move_creature(bug, 1, 0, 3)
        self.assertEqual((bug.x, bug.y), (3, 2))
        self.assertTrue(world.get_cell(0, 2).is_empty())

    def test_stops_before_rock(self):
        world = make_world()
        bug = world.add_creature(WAIT, 1, 0)
        world.move_creature(bug, 1, 0, 10)
        self.assertEqual((bug.x, bug.y), (3, 0))

    def test_stops_at_border(self):
        world = make_world()
        bug = world.add_creature(WAIT, 1, 1)
        world.move_creature(bug, -1, -1, 5)
        self.assertEqual((bug.x, bug.y), (0, 0))


class AttackConsumeTest(unittest.TestCase):

    def test_attack_creature(self):
        world = make_world()
        bug = world.add_creature(WAIT, 1, 1)
        enemy = world.add_creature(ENEMY_WAIT, 2, 1)
        world.attack_at(bug, 1, 0, 10)
        self.assertEqual(enemy.health, 40)

    def test_attack_kills_at_once(self):
        world = make_world()
        bug = world.add_creature(WAIT, 1, 1)
        enemy = world.add_creature(ENEMY_WAIT, 2, 1)
        world.attack_at(bug, 1, 0, 50)
        self.assertFalse(enemy.alive)
        self.assertTrue(world.get_cell(2, 1).is_empty())

    def test_attack_rock_and_own_terrain(self):
        world = make_world()
        bug = world.add_creature(WAIT, 3, 0)
        world.attack_at(bug, 1, 0, 30)
        self.assertEqual(world.get_cell(4, 0).get_object().reserve, 70)
        world.attack_at(bug, 0, 0, 30)
        self.assertEqual(world.get_cell(3, 0).terrain.reserve, 70)

    def test_attack_outside_does_nothing(self):
        world = make_world()
        bug = world.add_creature(WAIT, 0, 0)
        world.attack_at(bug, -1, 0, 30)
        self.assertEqual(bug.health, 50)

    def test_consume_heals(self):
        world = make_world()
        bug = world.add_creature(WAIT, 1, 1)
        world.consume_at(bug, 0, 0, 10, 15)
        self.assertEqual(bug.health, 65)
        self.assertEqual(world.get_cell(1, 1).terrain.reserve, 90)


class ReproduceTest(unittest.TestCase):

    def test_reproduce(self):
        world = make_world()
        mother = world.add_creature(WAIT, 1, 1)
        world.reproduce(mother, 1, 0, 20)
        child = world.get_cell(2, 1).get_creature()
        self.assertEqual(mother.health, 30)
        self.assertEqual((child.health, child.age, child.species), (20, 0, "Bug"))

    def test_needs_more_health_than_given(self):
        world = make_world()
        mother = world.add_creature(WAIT, 1, 1)
        world.reproduce(mother, 1, 0, 50)
        self.assertTrue(world.get_cell(2, 1).is_empty())
        self.assertEqual(mother.health, 50)

    def test_needs_empty_cell(self):
        world = make_world()
        mother = world.add_creature(WAIT, 3, 0)
        world.reproduce(mother, 1, 0, 10)
        self.assertEqual(len(world.creatures), 1)


class SeeAndNameTest(unittest.TestCase):

    def test_see(self):
        world = make_world()
        bug = world.add_creature(WAIT, 2, 0)     # vision 3
        world.add_creature(WAIT, 1, 0)
        world.add_creature(ENEMY_WAIT, 3, 0)
        self.assertEqual(world.see(bug, 2, 0), ALLY)      # la propia casilla
        self.assertEqual(world.see(bug, 1, 0), ALLY)
        self.assertEqual(world.see(bug, 3, 0), ENEMY)
        self.assertEqual(world.see(bug, 4, 0), OBJECT)
        self.assertEqual(world.see(bug, 2, 2), GROUND)
        self.assertEqual(world.see(bug, 2, -1), OBJECT)   # el borde es un muro
        self.assertEqual(world.see(bug, 2, 4), NONE)      # fuera de la vision

    def test_name(self):
        world = make_world()
        bug = world.add_creature(WAIT, 2, 0)
        self.assertEqual(world.name_at(bug, 4, 0), "Rock")
        self.assertEqual(world.name_at(bug, 1, 1), "Grass")
        self.assertEqual(world.name_at(bug, 2, 0), "Bug")
        self.assertEqual(world.name_at(bug, 2, -1), "")
        self.assertEqual(world.name_at(bug, 2, 4), "")


class PerceptionsTest(unittest.TestCase):

    def test_self_and_world(self):
        world = make_world()
        bug = world.add_creature(WAIT, 1, 2)
        world.add_creature(ENEMY_WAIT, 4, 4)
        read = world.get_perception
        self.assertEqual((read(bug, "x"), read(bug, "y"), read(bug, "health")), (1, 2, 50))
        self.assertEqual((read(bug, "species"), read(bug, "faction")), ("Bug", "bugs"))
        self.assertEqual((read(bug, "terrain_here"), read(bug, "reserve_here")), ("Grass", 100))
        self.assertEqual((read(bug, "width"), read(bug, "height"), read(bug, "tick")), (5, 5, 0))
        self.assertEqual(read(bug, "total_creatures"), 1)
        self.assertEqual(read(bug, "total_allies"), 0)
        self.assertEqual(read(bug, "total_enemies"), 1)

    def test_random_between_0_and_99(self):
        world = make_world()
        bug = world.add_creature(WAIT, 1, 2)
        for i in range(200):
            value = world.get_perception(bug, "random")
            self.assertTrue(0 <= value <= 99)

    def test_nearest_enemy(self):
        world = make_world()
        bug = world.add_creature(WAIT, 0, 0)
        world.add_creature(ENEMY_WAIT, 2, 2)
        world.add_creature(ENEMY_WAIT, 3, 1)
        read = world.get_perception
        self.assertEqual(read(bug, "enemies_near"), 2)
        self.assertEqual((read(bug, "enemy_dist"), read(bug, "enemy_dx"), read(bug, "enemy_dy")), (2, 1, 1))

    def test_nothing_near(self):
        world = make_world()
        bug = world.add_creature(WAIT, 0, 4)
        read = world.get_perception
        self.assertEqual((read(bug, "ally_dist"), read(bug, "ally_dx"), read(bug, "ally_dy")), (-1, 0, 0))
        self.assertEqual(read(bug, "objects_near"), 0)

    def test_nearest_object(self):
        world = make_world()
        bug = world.add_creature(WAIT, 2, 1)
        read = world.get_perception
        self.assertEqual((read(bug, "object_dist"), read(bug, "object_dx"), read(bug, "object_dy")), (2, 1, -1))

    def test_roars_are_heard_next_tick(self):
        world = make_world()
        bug = world.add_creature(WAIT, 0, 0)
        other = world.add_creature(WAIT, 1, 0)
        world.emit_roar(other, "AWOOO")
        self.assertEqual(world.get_perception(bug, "roars_near"), 0)
        Simulator(world).end_of_tick()
        self.assertEqual(world.get_perception(bug, "roars_near"), 1)
        self.assertEqual(world.get_perception(bug, "last_roar"), "AWOOO")
        self.assertEqual(world.get_perception(other, "roars_near"), 0)   # no se oye a si misma


class SimulatorTest(unittest.TestCase):

    def test_end_of_tick_rules(self):
        world = make_world()
        bug = world.add_creature(WAIT, 1, 1)
        world.get_cell(0, 0).terrain.take_damage(10)
        world.get_cell(4, 0).get_object().take_damage(100)

        Simulator(world).end_of_tick()

        self.assertEqual((bug.health, bug.age), (49, 1))
        self.assertEqual(world.get_cell(0, 0).terrain.reserve, 92)
        self.assertTrue(world.get_cell(4, 0).is_empty())     # la roca agotada desaparece
        self.assertEqual(world.tick, 1)

    def test_dies_of_old_age(self):
        world = make_world()
        old = make_program("wait(1)\n", lifespan=2)
        bug = world.add_creature(old, 1, 1)
        Simulator(world).run(2)
        self.assertFalse(bug.alive)

    def test_runtime_error_kills_creature(self):
        world = make_world()
        bad = make_program("a = 1 / 0\nwait(1)\n")
        bug = world.add_creature(bad, 1, 1)
        Simulator(world).step()
        self.assertFalse(bug.alive)
        self.assertIn("murió por un error", world.logger.messages[-1])

    def test_newborn_plays_next_tick(self):
        world = make_world()
        breeder = make_program("reproduce(1, 0, 10)\nwait(100)\n")
        mother = world.add_creature(breeder, 1, 1)
        simulator = Simulator(world)
        simulator.play_turns()
        child = world.get_cell(2, 1).get_creature()
        state = simulator.interpreter.get_state(child)
        self.assertEqual(state.pc, 0)    # la cria no ha ejecutado nada todavia

    def test_same_seed_same_result(self):
        def run_once():
            world = make_world()
            walker = make_program("move(random % 3 - 1, random % 3 - 1, 1)\n")
            for x in range(3):
                world.add_creature(walker, x, 2)
            Simulator(world).run(20)
            positions = []
            for creature in world.creatures:
                positions.append((creature.x, creature.y))
            return positions

        self.assertEqual(run_once(), run_once())


if __name__ == "__main__":
    unittest.main()
