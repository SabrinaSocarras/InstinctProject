# Nexus-7 — Proyecto Instinct

Simulación de un ecosistema artificial programado en el lenguaje **Instinct**.

En el planeta remoto Nexus-7, una civilización tecnológica desapareció y dejó una red de robots
autónomos que siguen ejecutando sus programas originales: buscan energía, defienden su territorio,
se atacan y se reproducen. Cada especie de robot tiene su comportamiento escrito en un archivo
`.ins`; el intérprete lo ejecuta y la simulación muestra las consecuencias.

## Requisitos

- Python 3.10 o superior (probado con Python 3.13).
- Nada más: la interfaz usa **tkinter**, que viene incluido con Python.

## Cómo ejecutarlo

Todos los comandos se ejecutan desde la carpeta raíz del proyecto (`InstinctProject`).

| Qué | Comando |
|---|---|
| Interfaz visual | `py app.py` |
| Simulación en la terminal, sin ventana (50 ticks) | `py main.py` |
| Simulación en la terminal con N ticks | `py main.py 200` |
| Todos los tests | `py -m unittest discover -s src/tests -t . -p "test_*.py"` |

> En Linux o macOS se usa `python3` en lugar de `py`.

### Uso de la interfaz

1. **Preparación:** elige un mapa en el desplegable, elige una especie en `[ ESPECIES ]` y haz
   **clic izquierdo** en una casilla para colocar un robot (**clic derecho** para quitarlo).
2. **Simulación:** `▶ PLAY` arranca, `❚❚ PAUSA` detiene y `▶| 1 TICK` avanza un solo tick.
   Velocidades: **x2**, **x10** y **x30** ticks por segundo.
3. **Reiniciar:** `⟲ REINICIAR` vuelve a la preparación con el mismo mapa y los mismos robots.
4. **Registro:** abajo se ven los errores de carga (rojo), los rugidos (amarillo), lo que dicen
   las criaturas y las muertes.

## Añadir criaturas, terrenos, objetos y mapas

La aplicación carga al arrancar todo lo que haya en `assets/`, en este orden:

| Tipo | Carpeta | Extensión |
|---|---|---|
| Terrenos | `assets/terrains/` | `.te` |
| Objetos | `assets/objects/` | `.ob` |
| Mapas | `assets/maps/` | `.map` |
| Criaturas | `assets/creatures/` | `.ins` |

Basta con copiar el archivo en su carpeta y volver a abrir la aplicación. Si un archivo tiene
errores, se informa en el registro con el archivo y la línea, y el resto sigue funcionando.
Los terrenos, objetos y especies que la interfaz no conoce se dibujan con un color automático.

## Contenido incluido

**Especies de Nexus-7**

| Especie | Facción | Color | Comportamiento |
|---|---|---|---|
| Pulse | pulse | cian | Exploradores: recorren el mapa, absorben baterías y cristales, huyen y se reproducen. |
| Titan | titan | naranja | Guardianes: defienden su zona, atacan a quien se acerca y se retiran si están dañados. |
| Vita | vita | verde | Mantenimiento: comen con prudencia, evitan peleas, se avisan con rugidos y se reproducen en grupo. |

También están las criaturas de ejemplo del enunciado: Hobbit, Ent, Dwarf y Uruk.

**Terrenos:** Grass (`.`), MetalGround (`m`), EnergyField (`~`).
**Objetos:** Rock (`#`), EnergyCell (`e`), PowerCrystal (`*`), RuinBlock (`R`).
**Mapas:** Nexus-7 Sector Alfa, Ruinas de la Ciudadela y Plain with rocks.

## Estructura del proyecto

```
app.py                  interfaz visual
main.py                 simulación en la terminal
assets/                 criaturas, terrenos, objetos y mapas
src/language/           compilador e intérprete de Instinct
    tokenizer.py        texto -> tokens
    parser.py           tokens -> árbol (AST)
    ast_nodes.py        nodos del AST: cada uno sabe validarse y ejecutarse
    actions.py          las 7 acciones, una clase por acción
    interpreter.py      ejecuta el turno de una criatura
src/world/              el mundo simulado
    elements.py         Terrain, WorldObject y Creature (jerarquía de Element)
    cell.py             una casilla del mapa
    loaders.py          carga de .te, .ob, .map e .ins
    world.py            acciones, see/name y reglas del mundo
    perceptions.py      las 31 percepciones
    simulator.py        el bucle de ticks
src/gui/                la ventana (tkinter)
src/utils/              interfaces compartidas y registro (logger)
src/tests/              tests
docs/informe.md         informe del proyecto
```

## Autores

Sabrina Socarras Arnaiz y Pablo Rodriguez Curbelo.
