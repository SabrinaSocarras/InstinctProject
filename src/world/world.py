import random

from ..utils.interfaces import WorldInterface, NONE, GROUND, OBJECT, ALLY, ENEMY
from ..utils.logger import Logger
from .elements import Creature
from .perceptions import Perceptions


#el mundo: la rejilla de casillas con sus terrenos, objetos y criaturas
#implementa WorldInterface, que es lo que el interprete le pide al mundo
#(las acciones, las percepciones y las funciones see y name)
class World(WorldInterface):

    def __init__(self, map_spec, catalog, seed=None, logger=None):
        self.cells = map_spec.build_cells(catalog)   # cells[y][x]
        self.width = map_spec.width
        self.height = map_spec.height
        self.creatures = []
        self.tick = 0

        #un solo generador con semilla para todo lo aleatorio (seccion 2.6)
        #asi una simulacion se puede repetir igual si se guarda la semilla
        self.seed = seed
        self.rng = random.Random(seed)

        #rugidos: los de este tick y los del tick anterior (que son los que se oyen)
        self.roars_this_tick = []
        self.roars_last_tick = []

        if logger is None:
            logger = Logger()
        self.logger = logger

        self.perceptions = Perceptions(self)

    # --- Casillas ---

    def in_bounds(self, x, y):
        return 0 <= x < self.width and 0 <= y < self.height

    def get_cell(self, x, y):
        return self.cells[y][x]

    #distancia entre dos casillas: el mayor de los dos desplazamientos (seccion 2.6)
    #asi las 8 casillas vecinas estan a distancia 1
    def distance(self, x1, y1, x2, y2):
        return max(abs(x1 - x2), abs(y1 - y2))

    # --- Colocar y quitar criaturas ---

    #para la fase de preparacion y para las crias
    def add_creature(self, program, x, y, health=None):
        if not self.in_bounds(x, y):
            raise ValueError("La casilla (" + str(x) + ", " + str(y) + ") está fuera del mapa")
        cell = self.get_cell(x, y)
        if not cell.is_empty():
            raise ValueError("La casilla (" + str(x) + ", " + str(y) + ") está ocupada")

        creature = Creature(program, x, y, health)
        cell.place(creature)
        self.creatures.append(creature)
        self.perceptions.start_turn()   # cambio el mundo: lo que se vio antes ya no vale
        return creature

    def remove_creature(self, creature):
        creature.alive = False
        self.get_cell(creature.x, creature.y).clear()
        self.creatures.remove(creature)
        self.perceptions.start_turn()   # cambio el mundo: lo que se vio antes ya no vale

    # --- Acciones ---

    #avanza hasta speed casillas, una a una, y se para antes de la primera que no pueda pisar
    def move_creature(self, creature, dx, dy, speed):
        steps = 0
        while steps < speed:
            new_x = creature.x + dx
            new_y = creature.y + dy
            if not self.in_bounds(new_x, new_y):
                break
            if not self.get_cell(new_x, new_y).is_empty():
                break

            self.get_cell(creature.x, creature.y).clear()
            self.get_cell(new_x, new_y).place(creature)
            creature.x = new_x
            creature.y = new_y
            steps += 1

    def attack_at(self, creature, dx, dy, damage):
        target_x = creature.x + dx
        target_y = creature.y + dy

        #fuera del mapa no hay a que darle: no pasa nada
        if not self.in_bounds(target_x, target_y):
            return

        cell = self.get_cell(target_x, target_y)

        #con (0, 0) el objetivo es el terreno bajo la propia criatura
        if dx == 0 and dy == 0:
            target = cell.terrain
        else:
            target = cell.top()

        target.take_damage(damage)

        #si una criatura se queda sin vida muere ahi mismo (seccion 3.4)
        victim = cell.get_creature()
        if victim is not None and victim is not creature and victim.health <= 0:
            self.logger.log("Tick " + str(self.tick) + ": " + creature.species + " mató a " + victim.species)
            self.remove_creature(victim)

    #igual que attack y ademas la criatura gana heal de vida
    def consume_at(self, creature, dx, dy, damage, heal):
        #fuera del mapa la accion no hace nada (seccion 3.4): tampoco cura
        if not self.in_bounds(creature.x + dx, creature.y + dy):
            return
        self.attack_at(creature, dx, dy, damage)
        creature.health = creature.health + heal

    #si algo falla no pasa nada ("aborto natural")
    def reproduce(self, creature, dx, dy, health):
        target_x = creature.x + dx
        target_y = creature.y + dy

        if not self.in_bounds(target_x, target_y):
            return
        if not self.get_cell(target_x, target_y).is_empty():
            return
        if creature.health <= health:
            return

        creature.health = creature.health - health
        self.add_creature(creature.program, target_x, target_y, health)

    def emit_roar(self, creature, text):
        #se guarda donde estaba al rugir, porque se oye en el tick siguiente
        self.roars_this_tick.append((creature, creature.x, creature.y, text))
        self.logger.log("Tick " + str(self.tick) + ": " + creature.species + " ruge: " + str(text))

    def emit_say(self, creature, text):
        self.logger.log("Tick " + str(self.tick) + ": " + creature.species + " dice: " + str(text))

    # --- Percepciones  ---

    def get_perception(self, creature, name):
        return self.perceptions.read(creature, name)

    # --- Funciones see y name  ---

    def see(self, creature, x, y):
        #primero se comprueba la vision, antes que todo lo demas
        if self.distance(creature.x, creature.y, x, y) > creature.vision:
            return NONE

        #el borde del mapa se comporta como un muro
        if not self.in_bounds(x, y):
            return OBJECT

        cell = self.get_cell(x, y)
        if cell.get_object() is not None:
            return OBJECT

        other = cell.get_creature()
        if other is not None:
            #la propia casilla tambien devuelve ALLY
            if creature.is_ally_of(other):
                return ALLY
            return ENEMY

        return GROUND

    def name_at(self, creature, x, y):
        if self.distance(creature.x, creature.y, x, y) > creature.vision:
            return ""
        if not self.in_bounds(x, y):
            return ""
        return self.get_cell(x, y).top().name
