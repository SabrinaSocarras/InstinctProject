from ..language.interpreter import Interpreter

#hace avanzar el mundo tick a tick 
#no sabe nada de la interfaz: se puede usar desde la terminal o desde una ventana
class Simulator:

    def __init__(self, world, interpreter=None):
        self.world = world
        if interpreter is None:
            interpreter = Interpreter()
        self.interpreter = interpreter

    #un tick completo: el turno de cada criatura y luego las reglas del fin del tick
    def step(self):
        self.play_turns()
        self.end_of_tick()

    def run(self, ticks):
        for i in range(ticks):
            self.step()

    def play_turns(self):
        #copio la lista antes de empezar: las crias que nazcan en este tick
        #no estan en la copia, asi juegan por primera vez en el tick siguiente
        turn_order = list(self.world.creatures)

        #el orden de los turnos se sortea en cada tick
        self.world.rng.shuffle(turn_order)

        for creature in turn_order:
            #puede haber muerto en este mismo tick (la mataron antes de su turno)
            if not creature.alive:
                continue
            #al empezar su turno se actualizan sus percepciones
            self.world.perceptions.start_turn()
            try:
                self.interpreter.execute_turn(creature, creature.program, self.world)
            except Exception as error:
                #error de ejecucion: a la criatura le da un ictus y se muere (seccion 2.8)
                self.world.logger.log("Tick " + str(self.world.tick) + ": " + creature.species
                                    + " murió por un error: " + str(error))
                self.world.remove_creature(creature)

    def end_of_tick(self):
        world = self.world

        #1 y 2: todas pierden 1 de vida y suman 1 de edad, y mueren las que toque
        for creature in list(world.creatures):
            creature.grow_old()
            if creature.should_die():
                if creature.health <= 0:
                    reason = "sin vida"
                else:
                    reason = "de vieja"
                world.logger.log("Tick " + str(world.tick) + ": " + creature.species + " murió " + reason)
                world.remove_creature(creature)

        #3 y 4: el terreno se regenera y los objetos agotados desaparecen
        for row in world.cells:
            for cell in row:
                cell.terrain.regenerate()
                obj = cell.get_object()
                if obj is not None and obj.is_depleted():
                    cell.clear()

        #los rugidos de este tick son los que se oyen en el siguiente
        world.roars_last_tick = world.roars_this_tick
        world.roars_this_tick = []

        world.tick += 1
