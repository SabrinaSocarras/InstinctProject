from abc import ABC, abstractmethod


#clase base de todo lo que ocupa una casilla: terreno, objeto o criatura
class Element(ABC):

    def __init__(self, name):
        self.name = name

    #true si una criatura puede entrar en la casilla
    @abstractmethod
    def is_walkable(self):
        pass

    #lo que le hacen attack y consume, cada uno lo resuelve a su manera
    @abstractmethod
    def take_damage(self, amount):
        pass


# --- Especificaciones (lo que se lee de los archivos .te y .ob) ---

class ElementSpec(ABC):

    def __init__(self, name, char, resource_max):
        self.name = name
        self.char = char
        self.resource_max = resource_max

    #crea una instancia nueva con la reserva llena
    @abstractmethod
    def create(self):
        pass


class TerrainSpec(ElementSpec):

    def __init__(self, name, char, resource_max, regen):
        super().__init__(name, char, resource_max)
        self.regen = regen

    def create(self):
        return Terrain(self)

    def __repr__(self):
        return "TerrainSpec(" + self.name + ")"


class ObjectSpec(ElementSpec):

    def create(self):
        return WorldObject(self)

    def __repr__(self):
        return "ObjectSpec(" + self.name + ")"


# --- Instancias que viven en el mapa ---

class Terrain(Element):

    def __init__(self, spec):
        super().__init__(spec.name)
        self.spec = spec
        self.reserve = spec.resource_max

    def is_walkable(self):
        return True

    #el terreno no desaparece, se queda en 0 hasta que se regenere
    def take_damage(self, amount):
        self.reserve = self.reserve - amount
        if self.reserve < 0:
            self.reserve = 0

    #regla 3 del fin del tick: se recupera regen sin pasar del max
    def regenerate(self):
        self.reserve = self.reserve + self.spec.regen
        if self.reserve > self.spec.resource_max:
            self.reserve = self.spec.resource_max


class WorldObject(Element):

    def __init__(self, spec):
        super().__init__(spec.name)
        self.spec = spec
        self.reserve = spec.resource_max

    def is_walkable(self):
        return False

    def take_damage(self, amount):
        self.reserve = self.reserve - amount

    #regla 4 del fin del tick: con reserva 0 o menos desaparece
    def is_depleted(self):
        return self.reserve <= 0


class Creature(Element):

    #contador para darle un id distinto a cada criatura
    next_id = 1

    def __init__(self, program, x, y, health=None):
        header = program.header
        super().__init__(header["creature"])

        self.id = Creature.next_id
        Creature.next_id += 1

        #si no me dan la vida (una cria) uso la de la cabecera
        if health is None:
            health = header["health"]

        self.program = program
        self.species = header["creature"]
        self.faction = header["faction"]
        self.health = health
        self.vision = header["vision"]
        self.lifespan = header["lifespan"]
        self.age = 0
        self.x = x
        self.y = y
        self.alive = True

    def is_walkable(self):
        return False

    #a una criatura el golpe le quita vida
    def take_damage(self, amount):
        self.health = self.health - amount

    #aliadas si sus facciones son exactamente la misma cadena
    def is_ally_of(self, other):
        return self.faction == other.faction

    #regla 1 del fin del tick, se pierde 1 de vida y se suma 1 de edad
    def grow_old(self):
        self.health = self.health - 1
        self.age = self.age + 1

    #regla 2 del fin del tick
    def should_die(self):
        return self.health <= 0 or self.age >= self.lifespan

    def __repr__(self):
        return "Creature(" + self.species + " en (" + str(self.x) + "," + str(self.y) + ") vida=" + str(self.health) + ")"
