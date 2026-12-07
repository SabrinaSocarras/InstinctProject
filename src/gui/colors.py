#colores de la interfaz: estilo terminal retro (fondo negro, texto verde)

BACKGROUND = "#000000"
PANEL = "#06120a"
BORDER = "#1f6f3f"
TEXT = "#33ff66"
TEXT_DIM = "#1a8a3a"
ALERT = "#ffcc00"
FONT = ("Consolas", 10)
FONT_BOLD = ("Consolas", 10, "bold")
FONT_TITLE = ("Consolas", 14, "bold")

#colores conocidos de nuestra tematica (nexus-7)
#las especies se buscan en minusculas, asi sirve "PULSE", "Pulse" o "pulse"
SPECIES_COLORS = {
    "pulse": "#00e5ff",    # cian
    "titan": "#ff6d00",    # naranja
    "vita": "#69f0ae",     # verde
}

TERRAIN_COLORS = {
    "Grass": "#0b3d1c",
    "MetalGround": "#2f353a",
    "EnergyField": "#0d47a1",
}

OBJECT_COLORS = {
    "Rock": "#8a8a8a",
    "EnergyCell": "#ffd600",
    "PowerCrystal": "#d500f9",
    "RuinBlock": "#6d4c41",
}

#colores bien distintos entre si para las especies que no conocemos
#(por ejemplo las que traigan los profesores). se reparten por orden de carga
SPECIES_PALETTE = ["#ff4081", "#ffeb3b", "#b388ff", "#ff1744", "#2979ff", "#f5f5f5",
                   "#c6ff00", "#ff9e80", "#ea80fc", "#00bfa5", "#bcaaa4", "#9e9e9e"]

#para terrenos y objetos que no conocemos se elige un color de estas listas
#segun el nombre, asi siempre sale el mismo
TERRAIN_DEFAULTS = ["#3e2723", "#1b5e20", "#263238", "#4a148c", "#004d40", "#33691e"]
OBJECT_DEFAULTS = ["#bcaaa4", "#90a4ae", "#a1887f", "#ce93d8", "#80cbc4", "#c5e1a5"]


#suma los codigos de las letras del nombre y usa el resto para elegir de la lista
def pick_by_name(name, options):
    total = 0
    for letter in name:
        total += ord(letter)
    return options[total % len(options)]


#color fijo de nuestras especies, o None si no es una de las nuestras
def known_species_color(name):
    if name.lower() in SPECIES_COLORS:
        return SPECIES_COLORS[name.lower()]
    return None


#reparte un color a cada especie cargada y devuelve un diccionario especie -> color
#las nuestras tienen su color fijo; las demas reciben, en orden, colores de la paleta
#que nadie este usando, asi dos especies no salen iguales mientras queden colores
def assign_species_colors(species_names):
    result = {}
    used = []
    for name in species_names:
        color = known_species_color(name)
        if color is not None:
            result[name] = color
            used.append(color)

    free = []
    for color in SPECIES_PALETTE:
        if color not in used:
            free.append(color)

    next_free = 0
    for name in species_names:
        if name in result:
            continue
        if next_free < len(free):
            result[name] = free[next_free]
            next_free += 1
        else:
            #si hay mas especies que colores, se repite uno segun el nombre
            result[name] = pick_by_name(name, SPECIES_PALETTE)
    return result


#la letra que se dibuja dentro de la bolita: la inicial, o las dos primeras
#letras si otra especie empieza igual (por ejemplo Hobbit -> Ho y Hunter -> Hu)
def make_species_labels(species_names):
    initials_count = {}
    for name in species_names:
        initial = name[0].upper()
        if initial not in initials_count:
            initials_count[initial] = 0
        initials_count[initial] += 1

    labels = {}
    for name in species_names:
        initial = name[0].upper()
        if initials_count[initial] > 1:
            labels[name] = initial + name[1:2].lower()
        else:
            labels[name] = initial
    return labels


def terrain_color(name):
    if name in TERRAIN_COLORS:
        return TERRAIN_COLORS[name]
    return pick_by_name(name, TERRAIN_DEFAULTS)


def object_color(name):
    if name in OBJECT_COLORS:
        return OBJECT_COLORS[name]
    return pick_by_name(name, OBJECT_DEFAULTS)


#oscurece un color segun cuanto le queda: fraction 1 = color normal, 0 = casi negro
#sirve para ver en el mapa que terrenos estan agotados
def darken(color, fraction):
    if fraction < 0:
        fraction = 0
    if fraction > 1:
        fraction = 1
    #minimo un 30% de brillo para que se siga viendo que terreno es
    fraction = 0.3 + 0.7 * fraction

    red = int(color[1:3], 16)
    green = int(color[3:5], 16)
    blue = int(color[5:7], 16)

    red = int(red * fraction)
    green = int(green * fraction)
    blue = int(blue * fraction)

    return "#%02x%02x%02x" % (red, green, blue)
