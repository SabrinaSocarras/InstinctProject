"""Interfaces y constantes compartidas entre el intérprete y el mundo.

El intérprete (src/language/) solo conoce estas interfaces, nunca las
clases concretas del mundo. El mundo (src/world/) las implementa.

Cualquier cambio en este archivo afecta a ambos módulos, así que se
discute en un PR antes de mergear.
"""

from abc import ABC, abstractmethod


# --- Constantes del lenguaje (sección 2.6 del PDF) -------------------------

NONE = -1      # Casilla fuera del radio de visión
GROUND = 0     # Solo terreno
OBJECT = 1     # Objeto (o borde del mapa)
ALLY = 2       # Criatura de la misma facción (incluye la propia casilla)
ENEMY = 3      # Criatura de otra facción


# --- Lo que el intérprete espera del mundo ---------------------------------

class WorldInterface(ABC):
    """Contrato que el mundo (src/world/world.py) debe implementar.

    El intérprete llama a estos métodos cuando ejecuta acciones,
    percepciones o las funciones see/name.
    """

    # --- Acciones (sección 2.4 del PDF) --------------------------------

    @abstractmethod
    def move_creature(self, creature, dx, dy, speed):
        """Avanza hasta `speed` casillas en la dirección (dx, dy).

        Se detiene antes de la primera casilla que no pueda pisar
        (fuera del mapa, con objeto o con criatura).
        Consume un solo turno aunque avance varias casillas.
        """
        ...

    @abstractmethod
    def attack_at(self, creature, dx, dy, damage):
        """Golpea lo que haya en la casilla adyacente en (dx, dy).

        Si hay criatura, pierde `damage` de vida. Si hay objeto o solo
        terreno, pierde `damage` de reserva. Con (0, 0), el objetivo
        es el terreno bajo la propia criatura.
        """
        ...

    @abstractmethod
    def consume_at(self, creature, dx, dy, damage, heal):
        """Igual que attack_at, y además `creature` gana `heal` de vida."""
        ...

    @abstractmethod
    def reproduce(self, creature, dx, dy, health):
        """Crea una cría de la misma especie en (dx, dy).

        Requiere casilla adyacente con solo terreno y que la madre
        tenga más de `health` puntos de vida. La madre pierde `health`.
        La cría nace con `health`, edad 0 y sin variables heredadas.
        """
        ...

    @abstractmethod
    def emit_roar(self, creature, text):
        """Registra un rugido. Otras criaturas lo oirán en el tick siguiente."""
        ...

    @abstractmethod
    def emit_say(self, creature, text):
        """Muestra un texto. No consume turno."""
        ...

    # --- Percepciones (sección 2.6 del PDF) ----------------------------

    @abstractmethod
    def get_perception(self, creature, name):
        """Devuelve el valor de la percepción `name` para `creature`.

        Debe cubrir todas las percepciones del PDF: health, age, lifespan,
        vision, species, faction, x, y, terrain_here, reserve_here,
        width, height, tick, total_creatures, total_allies, total_enemies,
        random, allies_near, enemies_near, objects_near, enemy_dist,
        enemy_dx, enemy_dy, ally_dist, ally_dx, ally_dy, object_dist,
        object_dx, object_dy, roars_near, last_roar.
        """
        ...

    # --- Funciones reservadas see y name (sección 2.6) -----------------

    @abstractmethod
    def see(self, creature, x, y):
        """Devuelve NONE/GROUND/OBJECT/ALLY/ENEMY para la casilla (x, y).

        Respeta el radio de visión de `creature`. Devuelve NONE si está
        fuera de ese radio, aunque esté dentro del mapa.
        """
        ...

    @abstractmethod
    def name_at(self, creature, x, y):
        """Devuelve el nombre de lo que hay en (x, y) como texto.

        Especie si hay criatura, nombre del objeto si hay objeto,
        nombre del terreno si no hay nada. Devuelve "" si está fuera
        del radio de visión o fuera del mapa.
        """
        ...


# --- Lo que el mundo espera del intérprete ---------------------------------

class InterpreterInterface(ABC):
    """Contrato que el intérprete (src/language/interpreter.py) implementa.

    El simulador llama a estos métodos para compilar criaturas y para
    ejecutar un turno de cada criatura viva.
    """

    @abstractmethod
    def compile(self, path):
        """Compila un archivo .ins y devuelve un objeto `Program`.

        Lanza una excepción con número de línea y mensaje si el archivo
        tiene errores léxicos, sintácticos o semánticos. El mundo captura
        esa excepción, la reporta en los logs y sigue funcionando con las
        demás criaturas.
        """
        ...

    @abstractmethod
    def execute_turn(self, creature, program, world):
        """Ejecuta un turno de `creature` según `program` en `world`.

        `program` es lo que devolvió `compile()` para la especie de la
        criatura. `world` implementa `WorldInterface`.

        El método vuelve cuando la criatura ejecuta una acción (cualquiera
        salvo `say`), o cuando se alcanzan 100 líneas sin acción (turno
        consumido como `wait(1)`). El intérprete guarda el estado de
        ejecución (program counter, variables, espera pendiente) entre
        llamadas.
        """
        ...