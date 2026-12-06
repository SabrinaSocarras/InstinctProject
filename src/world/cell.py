from .elements import Creature, WorldObject

class Cell:

    def __init__(self, terrain, occupant=None):
        self.terrain = terrain
        self.occupant = occupant

    #devuelve la criatura si hay una, si no None
    def get_creature(self):
        if isinstance(self.occupant, Creature):
            return self.occupant
        return None

    #devuelve el objeto si hay uno, si no None
    def get_object(self):
        if isinstance(self.occupant, WorldObject):
            return self.occupant
        return None

    #esto es solo terreno, se puede pisar, colocar una criatura o nacer una cria
    def is_empty(self):
        return self.occupant is None

    #esto es lo que esta mas arriba: el ocupante si hay si no el terreno.
    def top(self):
        if self.occupant is not None:
            return self.occupant
        return self.terrain

    def place(self, element):
        if self.occupant is not None:
            raise ValueError("La casilla ya está ocupada por " + self.occupant.name)
        self.occupant = element

    #quita al ocupante(criatura muerta, objeto agotado, criatura que se mueve)
    def clear(self):
        removed = self.occupant
        self.occupant = None
        return removed

    def __repr__(self):
        if self.occupant is None:
            return "Cell(" + self.terrain.name + ")"
        return "Cell(" + self.terrain.name + ", " + self.occupant.name + ")"
