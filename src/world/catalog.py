from .cell import Cell
from .elements import TerrainSpec


#guarda los terrenos y objetos cargados y los busca por nombre o por char
class ElementCatalog:

    def __init__(self):
        self.terrains = {}   # nombre -> TerrainSpec
        self.objects = {}    # nombre -> ObjectSpec
        self.chars = {}      # char -> TerrainSpec u ObjectSpec
        self.first_terrain = None

    def add_terrain(self, spec):
        self.check_unique(spec)
        self.terrains[spec.name] = spec
        self.chars[spec.char] = spec

        #el primer terreno que se carga es el que va debajo de los objetos del mapa
        if self.first_terrain is None:
            self.first_terrain = spec

    def add_object(self, spec):
        self.check_unique(spec)
        self.objects[spec.name] = spec
        self.chars[spec.char] = spec

    #el char tiene que ser distinto para cada terreno y objeto (seccion 3.2)
    def check_unique(self, spec):
        if spec.char in self.chars:
            other = self.chars[spec.char]
            raise ValueError("El char '" + spec.char + "' de " + spec.name + " ya lo usa " + other.name)
        if spec.name in self.terrains or spec.name in self.objects:
            raise ValueError("Ya existe un terreno u objeto llamado " + spec.name)

    #devuelve la especificacion con ese char, o None si nadie lo declara
    def by_char(self, char):
        if char in self.chars:
            return self.chars[char]
        return None


class MapSpec:

    def __init__(self, name, rows):
        self.name = name
        self.rows = rows
        self.width = len(rows[0])
        self.height = len(rows)

    #crea la rejilla de casillas, con instancias nuevas (reservas llenas)
    #devuelve una lista de filas: cells[y][x]
    def build_cells(self, catalog):
        cells = []
        for row in self.rows:
            cell_row = []
            for char in row:
                spec = catalog.by_char(char)
                if isinstance(spec, TerrainSpec):
                    cell_row.append(Cell(spec.create()))
                else:
                    #un objeto va encima del primer terreno declarado
                    terrain = catalog.first_terrain.create()
                    cell_row.append(Cell(terrain, spec.create()))
            cells.append(cell_row)
        return cells

    def __repr__(self):
        return "MapSpec(" + self.name + ", " + str(self.width) + "x" + str(self.height) + ")"
