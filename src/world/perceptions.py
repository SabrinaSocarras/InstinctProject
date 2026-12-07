
class Perceptions:

    def __init__(self, world):
        self.world = world

        #lo que se busco alrededor en este turno: (id de la criatura, tipo) -> posiciones
        #durante un turno el mundo no cambia hasta la accion, que termina el turno,
        #asi que no hace falta volver a buscar cada vez que el programa lee enemy_dist
        self.cache = {}

        self.table = {
            # sobre si misma
            "health": self.health,
            "age": self.age,
            "lifespan": self.lifespan,
            "vision": self.vision,
            "species": self.species,
            "faction": self.faction,
            "x": self.x,
            "y": self.y,
            "terrain_here": self.terrain_here,
            "reserve_here": self.reserve_here,
            # sobre el mundo
            "width": self.width,
            "height": self.height,
            "tick": self.tick,
            "total_creatures": self.total_creatures,
            "total_allies": self.total_allies,
            "total_enemies": self.total_enemies,
            "random": self.random,
            # sobre lo cercano
            "allies_near": self.allies_near,
            "enemies_near": self.enemies_near,
            "objects_near": self.objects_near,
            "enemy_dist": self.enemy_dist,
            "enemy_dx": self.enemy_dx,
            "enemy_dy": self.enemy_dy,
            "ally_dist": self.ally_dist,
            "ally_dx": self.ally_dx,
            "ally_dy": self.ally_dy,
            "object_dist": self.object_dist,
            "object_dx": self.object_dx,
            "object_dy": self.object_dy,
            "roars_near": self.roars_near,
            "last_roar": self.last_roar,
        }

    #el simulador la llama al empezar el turno de cada criatura (seccion 2.7, punto 2):
    #a partir de ahi las percepciones se vuelven a calcular con el mundo actual
    def start_turn(self):
        self.cache = {}

    def read(self, creature, name):
        if name not in self.table:
            raise ValueError("Percepción desconocida: " + name)
        method = self.table[name]
        return method(creature)

    # --- Sobre si misma ---

    def health(self, creature):
        return creature.health

    def age(self, creature):
        return creature.age

    def lifespan(self, creature):
        return creature.lifespan

    def vision(self, creature):
        return creature.vision

    def species(self, creature):
        return creature.species

    def faction(self, creature):
        return creature.faction

    def x(self, creature):
        return creature.x

    def y(self, creature):
        return creature.y

    def terrain_here(self, creature):
        return self.world.get_cell(creature.x, creature.y).terrain.name

    def reserve_here(self, creature):
        return self.world.get_cell(creature.x, creature.y).terrain.reserve

    # --- Sobre el mundo ---

    def width(self, creature):
        return self.world.width

    def height(self, creature):
        return self.world.height

    def tick(self, creature):
        return self.world.tick

    #todas sin contarse a si misma
    def total_creatures(self, creature):
        return len(self.world.creatures) - 1

    def total_allies(self, creature):
        count = 0
        for other in self.world.creatures:
            if other is not creature and creature.is_ally_of(other):
                count += 1
        return count

    def total_enemies(self, creature):
        count = 0
        for other in self.world.creatures:
            if not creature.is_ally_of(other):
                count += 1
        return count

    #entero entre 0 y 99, distinto cada vez que se lee
    def random(self, creature):
        return self.world.rng.randint(0, 99)

    # --- Sobre lo cercano ---

    #devuelve la lista de casillas (x, y, cell) dentro del radio de vision, sin la propia
    #siempre se recorren en el mismo orden (por filas, de arriba a abajo y de izquierda a derecha)
    def cells_in_vision(self, creature):
        result = []
        for y in range(creature.y - creature.vision, creature.y + creature.vision + 1):
            for x in range(creature.x - creature.vision, creature.x + creature.vision + 1):
                if x == creature.x and y == creature.y:
                    continue
                if self.world.in_bounds(x, y):
                    result.append((x, y, self.world.get_cell(x, y)))
        return result

    #devuelve las posiciones (x, y) de lo que se busca dentro del radio de vision:
    #kind es "ally", "enemy" u "object"
    #para aliados y enemigos se recorre la lista de criaturas (son pocas) en vez de
    #todas las casillas del radio, que con vision 6 son 169: asi es mucho mas rapido
    def find_near(self, creature, kind):
        key = (creature.id, kind)
        if key in self.cache:
            return self.cache[key]

        result = self.search_near(creature, kind)
        self.cache[key] = result
        return result

    def search_near(self, creature, kind):
        result = []

        if kind == "object":
            for x, y, cell in self.cells_in_vision(creature):
                if cell.get_object() is not None:
                    result.append((x, y))
            return result

        for other in self.world.creatures:
            if other is creature:
                continue
            if self.world.distance(creature.x, creature.y, other.x, other.y) > creature.vision:
                continue
            if kind == "ally" and creature.is_ally_of(other):
                result.append((other.x, other.y))
            if kind == "enemy" and not creature.is_ally_of(other):
                result.append((other.x, other.y))
        return result

    def allies_near(self, creature):
        return len(self.find_near(creature, "ally"))

    def enemies_near(self, creature):
        return len(self.find_near(creature, "enemy"))

    def objects_near(self, creature):
        return len(self.find_near(creature, "object"))

    #busca el mas cercano de ese tipo y devuelve (distancia, dx, dy)
    #si no hay ninguno devuelve (-1, 0, 0)
    #si hay empate se queda con el primero que encuentra; como siempre se recorre
    #en el mismo orden, mientras nada cambie se elige siempre el mismo (seccion 2.6)
    def nearest(self, creature, kind):
        best_dist = -1
        best_x = 0
        best_y = 0
        for x, y in self.find_near(creature, kind):
            dist = self.world.distance(creature.x, creature.y, x, y)
            if best_dist == -1 or dist < best_dist:
                best_dist = dist
                best_x = x
                best_y = y

        if best_dist == -1:
            return (-1, 0, 0)
        return (best_dist, self.direction(creature.x, best_x), self.direction(creature.y, best_y))

    #-1, 0 o 1 segun haya que ir hacia atras, quedarse o ir hacia delante
    def direction(self, start, end):
        if end > start:
            return 1
        if end < start:
            return -1
        return 0

    def enemy_dist(self, creature):
        return self.nearest(creature, "enemy")[0]

    def enemy_dx(self, creature):
        return self.nearest(creature, "enemy")[1]

    def enemy_dy(self, creature):
        return self.nearest(creature, "enemy")[2]

    def ally_dist(self, creature):
        return self.nearest(creature, "ally")[0]

    def ally_dx(self, creature):
        return self.nearest(creature, "ally")[1]

    def ally_dy(self, creature):
        return self.nearest(creature, "ally")[2]

    def object_dist(self, creature):
        return self.nearest(creature, "object")[0]

    def object_dx(self, creature):
        return self.nearest(creature, "object")[1]

    def object_dy(self, creature):
        return self.nearest(creature, "object")[2]

    # --- Rugidos ---

    #rugidos del tick anterior que se oyen desde aqui (dentro del radio de vision, sin los propios)
    def heard_roars(self, creature):
        heard = []
        for roarer, x, y, text in self.world.roars_last_tick:
            if roarer is creature:
                continue
            if self.world.distance(creature.x, creature.y, x, y) <= creature.vision:
                #last_roar es texto aunque hayan rugido un numero
                heard.append(str(text))
        return heard

    def roars_near(self, creature):
        return len(self.heard_roars(creature))

    def last_roar(self, creature):
        heard = self.heard_roars(creature)
        if len(heard) == 0:
            return ""
        return heard[-1]
