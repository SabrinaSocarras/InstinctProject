import unittest

from src.language.ast_nodes import Program
from src.world.cell import Cell
from src.world.elements import Creature, ObjectSpec, TerrainSpec, Terrain, WorldObject


def make_program(health=50, lifespan=10, faction="shire", name="Hobbit"):
    header = {"creature": name, "faction": faction, "health": health, "vision": 3, "lifespan": lifespan}
    return Program(header, [], {})


GRASS = TerrainSpec("Grass", ".", 100, 2)
ROCK = ObjectSpec("Rock", "#", 100)


class TerrainTest(unittest.TestCase):

    def test_starts_full_and_is_walkable(self):
        grass = GRASS.create()
        self.assertIsInstance(grass, Terrain)
        self.assertEqual(grass.reserve, 100)
        self.assertTrue(grass.is_walkable())

    def test_reserve_never_below_zero(self):
        grass = GRASS.create()
        grass.take_damage(150)
        self.assertEqual(grass.reserve, 0)

    def test_regenerates_up_to_max(self):
        grass = GRASS.create()
        grass.take_damage(3)
        grass.regenerate()
        self.assertEqual(grass.reserve, 99)
        grass.regenerate()
        self.assertEqual(grass.reserve, 100)

    def test_each_instance_has_its_own_reserve(self):
        a, b = GRASS.create(), GRASS.create()
        a.take_damage(10)
        self.assertEqual(b.reserve, 100)


class WorldObjectTest(unittest.TestCase):

    def test_not_walkable_and_depletes(self):
        rock = ROCK.create()
        self.assertIsInstance(rock, WorldObject)
        self.assertFalse(rock.is_walkable())
        rock.take_damage(100)
        self.assertTrue(rock.is_depleted())


class CreatureTest(unittest.TestCase):

    def test_takes_values_from_header(self):
        c = Creature(make_program(), 2, 3)
        self.assertEqual((c.species, c.faction, c.health, c.vision, c.lifespan, c.age), ("Hobbit", "shire", 50, 3, 10, 0))
        self.assertEqual((c.x, c.y), (2, 3))

    def test_custom_health_for_newborns(self):
        self.assertEqual(Creature(make_program(), 0, 0, health=20).health, 20)

    def test_take_damage_lowers_health(self):
        c = Creature(make_program(), 0, 0)
        c.take_damage(15)
        self.assertEqual(c.health, 35)

    def test_unique_ids(self):
        p = make_program()
        self.assertNotEqual(Creature(p, 0, 0).id, Creature(p, 0, 0).id)

    def test_allies_by_faction(self):
        a = Creature(make_program(faction="shire"), 0, 0)
        b = Creature(make_program(faction="shire", name="Other"), 0, 0)
        c = Creature(make_program(faction="isengard"), 0, 0)
        self.assertTrue(a.is_ally_of(b))
        self.assertFalse(a.is_ally_of(c))

    def test_grow_old_and_die_of_age(self):
        c = Creature(make_program(health=100, lifespan=2), 0, 0)
        c.grow_old()
        self.assertEqual((c.health, c.age), (99, 1))
        self.assertFalse(c.should_die())
        c.grow_old()
        self.assertTrue(c.should_die())

    def test_dies_without_health(self):
        c = Creature(make_program(health=1), 0, 0)
        c.grow_old()
        self.assertTrue(c.should_die())


class CellTest(unittest.TestCase):

    def test_empty_cell(self):
        cell = Cell(GRASS.create())
        self.assertTrue(cell.is_empty())
        self.assertIs(cell.top(), cell.terrain)
        self.assertIsNone(cell.get_creature())
        self.assertIsNone(cell.get_object())

    def test_object_and_creature(self):
        cell = Cell(GRASS.create(), ROCK.create())
        self.assertIsNotNone(cell.get_object())
        self.assertIsNone(cell.get_creature())
        self.assertEqual(cell.top().name, "Rock")

        cell2 = Cell(GRASS.create())
        hobbit = Creature(make_program(), 0, 0)
        cell2.place(hobbit)
        self.assertIs(cell2.get_creature(), hobbit)

    def test_cannot_place_on_occupied(self):
        cell = Cell(GRASS.create(), ROCK.create())
        with self.assertRaises(ValueError):
            cell.place(Creature(make_program(), 0, 0))

    def test_clear(self):
        cell = Cell(GRASS.create(), ROCK.create())
        self.assertEqual(cell.clear().name, "Rock")
        self.assertTrue(cell.is_empty())


if __name__ == "__main__":
    unittest.main()
