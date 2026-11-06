from .tokens import TokenType

#Acciones -> numero de argumentos que lleva
ACTIONS = {
    "move": 3,
    "attack": 3,
    "consume": 4,
    "reproduce": 3,
    "roar": 1,
    "say": 1,
    "wait": 1,
}

#Funciones -> numero de argumentos
FUNCTIONS = {
    "see": 2,
    "name": 2,
}

# nombre → valor
CONSTANTS = {
    "NONE": -1,
    "GROUND": 0,
    "OBJECT": 1,
    "ALLY": 2,
    "ENEMY": 3,
}

#Variables de solo lectura
PERCEPTIONS = {
    # Sobre sí misma
    "health", "age", "lifespan", "vision", "species", "faction",
    "x", "y", "terrain_here", "reserve_here",
    # Sobre el mundo
    "width", "height", "tick",
    "total_creatures", "total_allies", "total_enemies", "random",
    # Sobre lo cercano
    "allies_near", "enemies_near", "objects_near",
    "enemy_dist", "enemy_dx", "enemy_dy",
    "ally_dist", "ally_dx", "ally_dy",
    "object_dist", "object_dx", "object_dy",
    "roars_near", "last_roar",
}
