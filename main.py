import sys

from src.utils.logger import Logger
from src.world.loaders import ContentLoader
from src.world.simulator import Simulator
from src.world.world import World

ASSETS = "assets"
SEED = 42
CREATURES_PER_SPECIES = 3


#dibuja el mapa como texto: la primera letra de la especie si hay criatura,
#si no el char del objeto o del terreno
def draw(world):
    lines = []
    for row in world.cells:
        line = ""
        for cell in row:
            creature = cell.get_creature()
            obj = cell.get_object()
            if creature is not None:
                line += creature.species[0]
            elif obj is not None:
                line += obj.spec.char
            else:
                line += cell.terrain.spec.char
        lines.append(line)
    return "\n".join(lines)


#coloca cada especie en casillas libres al azar (con la semilla del mundo)
def place_creatures(world, programs, how_many):
    for species in programs:
        placed = 0
        while placed < how_many:
            x = world.rng.randint(0, world.width - 1)
            y = world.rng.randint(0, world.height - 1)
            if world.get_cell(x, y).is_empty():
                world.add_creature(programs[species], x, y)
                placed += 1


def main():
    ticks = 50
    if len(sys.argv) > 1:
        ticks = int(sys.argv[1])

    logger = Logger(echo=True)

    content = ContentLoader(ASSETS).load_all()
    for error in content.errors:
        logger.log("Error de carga: " + error)

    if len(content.maps) == 0:
        logger.log("No hay ningún mapa cargado")
        return

    map_name = list(content.maps)[0]
    world = World(content.maps[map_name], content.catalog, seed=SEED, logger=logger)
    place_creatures(world, content.programs, CREATURES_PER_SPECIES)

    print("Mapa: " + map_name)
    print(draw(world))
    print()

    simulator = Simulator(world)
    for i in range(ticks):
        simulator.step()
        if len(world.creatures) == 0:
            print("No queda ninguna criatura viva en el tick " + str(world.tick))
            break

    print()
    print("Después de " + str(world.tick) + " ticks:")
    print(draw(world))

    #cuantas quedan de cada especie
    counts = {}
    for creature in world.creatures:
        if creature.species not in counts:
            counts[creature.species] = 0
        counts[creature.species] += 1
    print("Vivas:", counts)


if __name__ == "__main__":
    main()
