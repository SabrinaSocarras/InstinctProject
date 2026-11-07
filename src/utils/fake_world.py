"""Mundo de mentira para probar el intérprete sin el módulo world real.

Implementa WorldInterface con valores controlados. No es parte del
proyecto de entrega, solo para tests.
"""

from .interfaces import WorldInterface, NONE, GROUND, OBJECT, ALLY, ENEMY


class FakeCreature:
    """Criatura mínima para tests: solo los atributos que el intérprete lee."""

    def __init__(self, x=0, y=0, health=100, vision=5, faction="test", species="Test"):
        self.id = id(self)
        self.x = x
        self.y = y
        self.health = health
        self.vision = vision
        self.faction = faction
        self.species = species
        self.age = 0
        self.lifespan = 1000


class FakeWorld(WorldInterface):
    """Mundo falso: registra las acciones y devuelve percepciones controladas."""

    def __init__(self):
        self.actions = []          # lista de ("nombre", args...) ejecutadas
        self.says = []
        self.roars = []
        self.perceptions = {}      # dict: nombre_percepcion → valor

    # --- Acciones ------------------------------------------------------
    def move_creature(self, creature, dx, dy, speed):
        self.actions.append(("move", dx, dy, speed))

    def attack_at(self, creature, dx, dy, damage):
        self.actions.append(("attack", dx, dy, damage))

    def consume_at(self, creature, dx, dy, damage, heal):
        self.actions.append(("consume", dx, dy, damage, heal))

    def reproduce(self, creature, dx, dy, health):
        self.actions.append(("reproduce", dx, dy, health))

    def emit_roar(self, creature, text):
        self.actions.append(("roar", text))
        self.roars.append(text)

    def emit_say(self, creature, text):
        self.actions.append(("say", text))
        self.says.append(text)

    # --- Percepciones --------------------------------------------------
    def get_perception(self, creature, name):
        if name in self.perceptions:
            return self.perceptions[name]
        # Valores por defecto para las percepciones que el intérprete puede pedir
        defaults = {
            "health": creature.health,
            "age": creature.age,
            "lifespan": creature.lifespan,
            "vision": creature.vision,
            "species": creature.species,
            "faction": creature.faction,
            "x": creature.x,
            "y": creature.y,
            "terrain_here": "Grass",
            "reserve_here": 100,
            "width": 20,
            "height": 20,
            "tick": 0,
            "total_creatures": 1,
            "total_allies": 0,
            "total_enemies": 0,
            "random": 42,
            "allies_near": 0,
            "enemies_near": 0,
            "objects_near": 0,
            "enemy_dist": -1,
            "enemy_dx": 0,
            "enemy_dy": 0,
            "ally_dist": -1,
            "ally_dx": 0,
            "ally_dy": 0,
            "object_dist": -1,
            "object_dx": 0,
            "object_dy": 0,
            "roars_near": 0,
            "last_roar": "",
        }
        return defaults.get(name, 0)

    # --- Funciones see / name -----------------------------------------
    def see(self, creature, x, y):
        return GROUND    # simplificado: siempre ground

    def name_at(self, creature, x, y):
        return "Grass"   # simplificado: siempre grass