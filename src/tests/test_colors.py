import unittest

from src.gui import colors


class SpeciesColorsTest(unittest.TestCase):

    def test_our_species_keep_their_color(self):
        result = colors.assign_species_colors(["PULSE", "Titan", "vita"])
        self.assertEqual(result["PULSE"], "#00e5ff")
        self.assertEqual(result["Titan"], "#ff6d00")
        self.assertEqual(result["vita"], "#69f0ae")

    def test_unknown_species_get_different_colors(self):
        names = ["Dwarf", "Ent", "Hobbit", "Uruk", "Hunter", "Elf", "Pulse"]
        result = colors.assign_species_colors(names)
        all_colors = []
        for name in names:
            all_colors.append(result[name])
        #ninguno repetido
        self.assertEqual(len(set(all_colors)), len(names))

    def test_more_species_than_colors_still_works(self):
        names = []
        for i in range(30):
            names.append("Bicho" + str(i))
        result = colors.assign_species_colors(names)
        self.assertEqual(len(result), 30)


class SpeciesLabelsTest(unittest.TestCase):

    def test_initial_when_unique(self):
        labels = colors.make_species_labels(["Dwarf", "Uruk"])
        self.assertEqual(labels["Dwarf"], "D")
        self.assertEqual(labels["Uruk"], "U")

    def test_two_letters_when_initial_repeats(self):
        labels = colors.make_species_labels(["Hobbit", "Hunter", "Ent", "Elf", "Uruk"])
        self.assertEqual(labels["Hobbit"], "Ho")
        self.assertEqual(labels["Hunter"], "Hu")
        self.assertEqual(labels["Ent"], "En")
        self.assertEqual(labels["Elf"], "El")
        self.assertEqual(labels["Uruk"], "U")


class DarkenTest(unittest.TestCase):

    def test_full_reserve_keeps_color(self):
        self.assertEqual(colors.darken("#ffffff", 1), "#ffffff")

    def test_empty_reserve_is_darker_but_visible(self):
        self.assertEqual(colors.darken("#ffffff", 0), "#4c4c4c")


if __name__ == "__main__":
    unittest.main()
