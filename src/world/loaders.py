import os
from abc import ABC, abstractmethod

from ..language.errors import InstinctError
from ..language.interpreter import Interpreter
from .catalog import ElementCatalog, MapSpec
from .elements import TerrainSpec, ObjectSpec


#error en un archivo de terreno, objeto o mapa, lleva el numero de linea
class LoadError(InstinctError):
    pass


# --- Terrenos y objetos ---

#los .te y los .ob tienen la misma forma:
#   terrain Grass      (o object Rock)
#   char .
#   resource_max 100
#   regen 2            (solo los terrenos)
#esta clase lee lo comun y cada subclase dice que claves espera y que construye
class KeyValueLoader(ABC):

    kind = ""        # "terrain" u "object": la primera clave del archivo
    int_keys = []    # claves con valor entero, todas obligatorias

    def load(self, path):
        with open(path, encoding="utf-8") as f:
            text = f.read()
        return self.parse(text)

    def parse(self, text):
        values = {}
        line_no = 0

        for raw in text.splitlines():
            line_no += 1
            line = raw.strip()

            #lineas vacias y comentarios se saltan
            if line == "" or line.startswith("#"):
                continue

            #separo la clave del resto: "resource_max 100" -> "resource_max", "100"
            parts = line.split(" ", 1)
            key = parts[0]
            rest = ""
            if len(parts) > 1:
                rest = parts[1].strip()

            if key == "char":
                value = self.read_char(rest, line_no)
            else:
                value = self.read_value(key, rest, line_no)

            #la primera clave tiene que ser "terrain Nombre" u "object Nombre"
            if len(values) == 0:
                if key != self.kind:
                    raise LoadError("Se esperaba '" + self.kind + " Nombre' y se encontró '" + key + "'", line_no)
                if " " in value:
                    raise LoadError("El nombre no puede tener espacios: " + value, line_no)
            elif key in values:
                raise LoadError("Clave duplicada '" + key + "'", line_no)
            elif key != "char" and key not in self.int_keys:
                raise LoadError("Clave desconocida '" + key + "'", line_no)

            if key in self.int_keys:
                value = self.read_int(key, value, line_no)

            values[key] = value

        if len(values) == 0:
            raise LoadError("Archivo vacío: falta '" + self.kind + " Nombre'", 1)

        if "char" not in values:
            raise LoadError("Falta la clave 'char'", line_no)
        for key in self.int_keys:
            if key not in values:
                raise LoadError("Falta la clave '" + key + "'", line_no)

        return self.build(values)

    #el char puede ser '#' (la roca), por eso aqui no se quitan los comentarios:
    #el valor es el primer caracter despues de la clave
    def read_char(self, rest, line_no):
        if rest == "":
            raise LoadError("Falta el valor de 'char'", line_no)
        extra = rest[1:].strip()
        if extra != "" and not extra.startswith("#"):
            raise LoadError("'char' debe ser un solo carácter, se encontró '" + rest + "'", line_no)
        return rest[0]

    #para el resto de claves si se quita un comentario al final de la linea
    def read_value(self, key, rest, line_no):
        if "#" in rest:
            rest = rest.split("#")[0]
        value = rest.strip()
        if value == "":
            raise LoadError("Falta el valor de '" + key + "'", line_no)
        return value

    def read_int(self, key, value, line_no):
        if not value.isdigit():
            raise LoadError("'" + key + "' debe ser un entero mayor o igual que 0, se encontró '" + value + "'", line_no)
        return int(value)

    #construye la especificacion a partir de las claves leidas
    @abstractmethod
    def build(self, values):
        pass


class TerrainLoader(KeyValueLoader):
    kind = "terrain"
    int_keys = ["resource_max", "regen"]

    def build(self, values):
        return TerrainSpec(values["terrain"], values["char"], values["resource_max"], values["regen"])


class ObjectLoader(KeyValueLoader):
    kind = "object"
    int_keys = ["resource_max"]

    def build(self, values):
        return ObjectSpec(values["object"], values["char"], values["resource_max"])


# --- Mapas ---

#primera linea: el nombre. cada linea siguiente: una fila de chars
class MapLoader:

    def __init__(self, catalog):
        self.catalog = catalog

    def load(self, path):
        with open(path, encoding="utf-8") as f:
            text = f.read()
        return self.parse(text)

    def parse(self, text):
        lines = text.splitlines()

        #quito las lineas vacias del final (un salto de linea de mas)
        while len(lines) > 0 and lines[-1].strip() == "":
            lines.pop()

        if len(lines) == 0 or lines[0].strip() == "":
            raise LoadError("La primera línea debe ser el nombre del mapa", 1)
        if len(lines) < 2:
            raise LoadError("El mapa no tiene filas", 1)
        if self.catalog.first_terrain is None:
            raise LoadError("No hay ningún terreno cargado para construir el mapa", 1)

        name = lines[0].strip()
        rows = lines[1:]
        width = len(rows[0])

        #la fila 0 esta en la linea 2 del archivo (la 1 es el nombre)
        line_no = 1
        for row in rows:
            line_no += 1
            if len(row) != width:
                raise LoadError("Todas las filas deben medir " + str(width) + ", esta mide " + str(len(row)), line_no)
            for char in row:
                if self.catalog.by_char(char) is None:
                    raise LoadError("Char desconocido '" + char + "': ningún terreno u objeto lo declara", line_no)

        return MapSpec(name, rows)


# --- Todo junto ---

#lo que quedo disponible despues de cargar: catalogo, mapas, criaturas y errores
class LoadedContent:

    def __init__(self):
        self.catalog = ElementCatalog()
        self.maps = {}        # nombre -> MapSpec
        self.programs = {}    # especie -> Program compilado
        self.errors = []      # textos "archivo: Línea N: mensaje"


#carga una carpeta con terrains/, objects/, maps/ y creatures/
#el orden importa (seccion 4.1): los mapas necesitan los terrenos y objetos ya cargados
#si un archivo esta mal se guarda el error y se sigue con los demas
class ContentLoader:

    def __init__(self, base_dir):
        self.base_dir = base_dir
        self.interpreter = Interpreter()

    def load_all(self):
        content = LoadedContent()
        self.load_terrains(content)
        self.load_objects(content)
        self.load_maps(content)
        self.load_creatures(content)
        return content

    def load_terrains(self, content):
        loader = TerrainLoader()
        files = self.list_files(content, "terrains", ".te")

        #grass.te se carga primero aunque no sea el primero en orden alfabetico:
        #es el terreno base y el que va debajo de los objetos de los mapas
        if "grass.te" in files:
            files.remove("grass.te")
            files.insert(0, "grass.te")

        for filename in files:
            try:
                spec = loader.load(os.path.join(self.base_dir, "terrains", filename))
                content.catalog.add_terrain(spec)
            except Exception as error:
                content.errors.append("terrains/" + filename + ": " + str(error))

    def load_objects(self, content):
        loader = ObjectLoader()
        for filename in self.list_files(content, "objects", ".ob"):
            try:
                spec = loader.load(os.path.join(self.base_dir, "objects", filename))
                content.catalog.add_object(spec)
            except Exception as error:
                content.errors.append("objects/" + filename + ": " + str(error))

    def load_maps(self, content):
        loader = MapLoader(content.catalog)
        for filename in self.list_files(content, "maps", ".map"):
            try:
                spec = loader.load(os.path.join(self.base_dir, "maps", filename))
                if spec.name in content.maps:
                    raise ValueError("Ya existe un mapa llamado " + spec.name)
                content.maps[spec.name] = spec
            except Exception as error:
                content.errors.append("maps/" + filename + ": " + str(error))

    def load_creatures(self, content):
        for filename in self.list_files(content, "creatures", ".ins"):
            try:
                program = self.interpreter.compile(os.path.join(self.base_dir, "creatures", filename))
                species = program.header["creature"]
                if species in content.programs:
                    raise ValueError("Ya existe una especie llamada " + species)
                content.programs[species] = program
            except Exception as error:
                content.errors.append("creatures/" + filename + ": " + str(error))

    #devuelve los nombres de archivo con esa extension, en orden alfabetico
    #(asi la carga es siempre igual y se sabe cual es el primer terreno)
    def list_files(self, content, subdir, extension):
        directory = os.path.join(self.base_dir, subdir)
        if not os.path.isdir(directory):
            content.errors.append(subdir + "/: la carpeta no existe")
            return []

        files = []
        for filename in sorted(os.listdir(directory)):
            if filename.endswith(extension):
                files.append(filename)
        return files
