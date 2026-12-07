import unittest

from src.world.catalog import ElementCatalog
from src.world.elements import TerrainSpec, ObjectSpec
from src.world.loaders import ContentLoader, LoadError, MapLoader, ObjectLoader, TerrainLoader

#los tests se ejecutan desde la carpeta InstinctProject
ASSETS = "assets"
BROKEN_ASSETS = "src/tests/data/broken_assets"


class TerrainLoaderTest(unittest.TestCase):

    def test_grass_from_pdf(self):
        spec = TerrainLoader().parse("# grass.te\nterrain Grass\nchar .\nresource_max 100\nregen 2\n")
        self.assertEqual((spec.name, spec.char, spec.resource_max, spec.regen), ("Grass", ".", 100, 2))

    def test_keys_in_any_order_and_inline_comments(self):
        spec = TerrainLoader().parse("terrain Lava\nregen 1  # poco\nresource_max 5\nchar ~\n")
        self.assertEqual((spec.char, spec.regen, spec.resource_max), ("~", 1, 5))

    def test_missing_regen(self):
        with self.assertRaises(LoadError):
            TerrainLoader().parse("terrain Grass\nchar .\nresource_max 100\n")

    def test_wrong_first_key(self):
        with self.assertRaises(LoadError) as ctx:
            TerrainLoader().parse("object Rock\nchar #\nresource_max 100\n")
        self.assertEqual(ctx.exception.line, 1)

    def test_bad_int_reports_line(self):
        with self.assertRaises(LoadError) as ctx:
            TerrainLoader().parse("terrain Grass\nchar .\nresource_max mucho\nregen 2\n")
        self.assertEqual(ctx.exception.line, 3)

    def test_negative_value(self):
        with self.assertRaises(LoadError):
            TerrainLoader().parse("terrain Grass\nchar .\nresource_max -1\nregen 2\n")

    def test_duplicate_and_unknown_keys(self):
        with self.assertRaises(LoadError):
            TerrainLoader().parse("terrain Grass\nchar .\nchar ,\nresource_max 1\nregen 2\n")
        with self.assertRaises(LoadError):
            TerrainLoader().parse("terrain Grass\nchar .\ncolor green\nresource_max 1\nregen 2\n")

    def test_char_must_be_one_character(self):
        with self.assertRaises(LoadError):
            TerrainLoader().parse("terrain Grass\nchar ..\nresource_max 1\nregen 2\n")

    def test_empty_file(self):
        with self.assertRaises(LoadError):
            TerrainLoader().parse("# solo un comentario\n\n")


class ObjectLoaderTest(unittest.TestCase):

    def test_rock_with_hash_char(self):
        spec = ObjectLoader().parse("# rock.ob\nobject Rock\nchar #\nresource_max 100\n")
        self.assertEqual((spec.name, spec.char, spec.resource_max), ("Rock", "#", 100))

    def test_regen_not_allowed_in_object(self):
        with self.assertRaises(LoadError):
            ObjectLoader().parse("object Rock\nchar #\nresource_max 100\nregen 2\n")


def base_catalog():
    catalog = ElementCatalog()
    catalog.add_terrain(TerrainSpec("Grass", ".", 100, 2))
    catalog.add_object(ObjectSpec("Rock", "#", 100))
    return catalog


class CatalogTest(unittest.TestCase):

    def test_duplicate_char_rejected(self):
        catalog = base_catalog()
        with self.assertRaises(ValueError):
            catalog.add_object(ObjectSpec("Tree", "#", 50))

    def test_default_terrain_is_first(self):
        catalog = base_catalog()
        catalog.add_terrain(TerrainSpec("Water", "~", 10, 1))
        self.assertEqual(catalog.first_terrain.name, "Grass")


class MapLoaderTest(unittest.TestCase):

    def test_valid_map(self):
        spec = MapLoader(base_catalog()).parse("Tiny\n..#\n#..\n")
        self.assertEqual((spec.name, spec.width, spec.height), ("Tiny", 3, 2))

    def test_build_cells_puts_objects_on_first_terrain(self):
        catalog = base_catalog()
        cells = MapLoader(catalog).parse("Tiny\n..#\n").build_cells(catalog)
        rock_cell = cells[0][2]
        self.assertEqual(rock_cell.terrain.name, "Grass")
        self.assertEqual(rock_cell.get_object().name, "Rock")
        self.assertTrue(cells[0][0].is_empty())

    def test_unknown_char_reports_char_and_line(self):
        with self.assertRaises(LoadError) as ctx:
            MapLoader(base_catalog()).parse("Tiny\n...\n.X.\n")
        self.assertEqual(ctx.exception.line, 3)
        self.assertIn("'X'", ctx.exception.message)

    def test_rows_must_have_same_length(self):
        with self.assertRaises(LoadError) as ctx:
            MapLoader(base_catalog()).parse("Tiny\n...\n..\n")
        self.assertEqual(ctx.exception.line, 3)

    def test_map_without_rows(self):
        with self.assertRaises(LoadError):
            MapLoader(base_catalog()).parse("Solo nombre\n")


class ContentLoaderTest(unittest.TestCase):

    def test_loads_project_assets(self):
        content = ContentLoader(ASSETS).load_all()
        self.assertEqual(content.errors, [])
        self.assertIn("Grass", content.catalog.terrains)
        self.assertIn("Rock", content.catalog.objects)
        self.assertIn("Plain with rocks", content.maps)
        self.assertEqual(sorted(content.programs), ["Dwarf", "Ent", "Hobbit", "Pulse", "Titan", "Uruk", "Vita"])

    def test_grass_is_first_terrain_even_if_not_alphabetical(self):
        #energy_field.te va antes que grass.te en orden alfabetico
        content = ContentLoader(ASSETS).load_all()
        self.assertEqual(content.catalog.first_terrain.name, "Grass")

    def test_bad_files_are_reported_and_the_rest_still_loads(self):
        content = ContentLoader(BROKEN_ASSETS).load_all()

        self.assertEqual(list(content.catalog.terrains), ["Grass"])
        self.assertEqual(list(content.maps), ["Good"])
        self.assertEqual(list(content.programs), ["Hobbit"])
        self.assertEqual(len(content.errors), 3)

        self.assertIn("broken.te", content.errors[0])
        self.assertIn("bad.map: Línea 2", content.errors[1])
        self.assertIn("bad.ins", content.errors[2])

    def test_missing_folders_are_reported(self):
        content = ContentLoader("src/tests/data/no_existe").load_all()
        self.assertEqual(len(content.errors), 4)


if __name__ == "__main__":
    unittest.main()
