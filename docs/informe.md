# Informe del proyecto: Nexus-7 (Instinct)

## 1. Resumen

Aplicación en Python que lee criaturas programadas en el lenguaje **Instinct** (archivos `.ins`),
las coloca en un mundo de casillas y simula su comportamiento por turnos (ticks). El proyecto tiene
las tres partes que pide el enunciado:

1. **Compilador e intérprete** de Instinct (`src/language/`).
2. **Mundo simulado** con terrenos, objetos, criaturas y las reglas de la simulación (`src/world/`).
3. **Aplicación visual** en tkinter (`src/gui/`, se abre con `py app.py`).

El simulador no depende de la interfaz: `py main.py` ejecuta una simulación completa en la terminal.

## 2. Temática

**Nexus-7**, un planeta donde una civilización tecnológica desapareció y dejó robots autónomos que
siguen ejecutando sus programas sin nadie que los coordine. Encaja con la idea del lenguaje: cada
especie tiene su "instinto" en un `.ins` y lo que ocurre en la simulación no lo programa nadie
directamente, sale de la interacción entre especies.

| Especie | Rol | Idea del comportamiento |
|---|---|---|
| **Pulse** | Exploradores | Recorren el mapa en una dirección durante unos pasos, absorben baterías (`EnergyCell`) y cristales (`PowerCrystal`), huyen de los enemigos y se reproducen cuando tienen vida de sobra. |
| **Titan** | Guardianes | Recuerdan su posición inicial y la defienden: atacan con fuerza a quien se acerca, se reparan con la energía del suelo, vuelven a su sitio y se retiran si quedan muy dañados. |
| **Vita** | Mantenimiento | Comen poco a poco, huyen de las peleas desfavorables, avisan al grupo con un rugido (como mucho una vez cada 10 ticks), se reúnen cuando oyen la alarma y se reproducen hasta un límite de 30. |

Terrenos propios: `MetalGround` (pobre en energía, no se regenera) y `EnergyField` (mucha energía,
se regenera rápido). Objetos propios: `EnergyCell`, `PowerCrystal` y `RuinBlock` (casi indestructible).
Mapas propios: *Nexus-7 Sector Alfa* y *Ruinas de la Ciudadela*.

Probando las tres especies juntas (5 de cada una, 400 ticks, 3 semillas por mapa), el resultado
cambia según el mapa: en *Sector Alfa* suelen ganar los Pulse por la cantidad de baterías, en las
*Ruinas* sobreviven a menudo los Vita (las salas los protegen) y los Titan resisten en casi todas
las partidas. Nadie programó esos resultados: salen de los instintos.

## 3. Arquitectura

```
 archivo .ins ──► Tokenizer ──► Parser ──► AST (Program) ──► check_semantic()
                                                              │
 .te / .ob / .map ──► loaders ──► catálogo + mapas            │
                                     │                        ▼
                                     └──────────► World ◄── Interpreter.execute_turn()
                                                   ▲
                                         Simulator.step()  (un tick)
                                                   ▲
                                 app.py (ventana)  o  main.py (terminal)
```

El intérprete solo conoce el mundo a través de `WorldInterface` (`src/utils/interfaces.py`):
las acciones, `get_perception`, `see` y `name_at`. El mundo implementa esa interfaz. Gracias a
eso el intérprete se puede probar con un mundo falso (`src/utils/fake_world.py`).

## 4. Cumplimiento del enunciado

### Lenguaje (sección 2)

| Requisito | Dónde |
|---|---|
| Cabecera: `creature` primero, las otras 4 en cualquier orden, todas obligatorias | `parser.py`, `parse_header` |
| Valores válidos: `health > 0`, `vision >= 1`, `lifespan > 0` | `parser.py`, `parse_header` |
| Formas de línea: etiqueta, `goto`, `if ... goto`, asignación, acción, comentarios | `parser.py`, `parse_sentence` |
| Palabras reservadas: solo `if`, `goto`, `and`, `or`, `not` | `tokens.py` |
| Las 7 acciones con sus argumentos exactos | `actions.py` |
| Enteros y texto; aritmética, `/` como `//`, comparaciones 0/1, lógicos con cualquier tipo | `ast_nodes.py`, `BinaryOp` y `UnaryOp` |
| Precedencia como Python | `parser.py`: `parse_or` → `parse_and` → `parse_comparison` → `parse_additive` → `parse_multiplicative` → `parse_unary` → `parse_primary` |
| `see` y `name`, las 5 constantes | `catalog.py`, `ast_nodes.py` (`FunctionCall`), `world.py` |
| Las 31 percepciones | `world/perceptions.py` |
| Modelo de turnos: continúa donde se quedó, `say` gratis, `wait(n)`, máximo 100 líneas, al llegar al final sigue desde `start:` en el próximo turno, variables que se conservan | `interpreter.py` |
| Errores de compilación con línea (etiqueta inexistente o duplicada, acción desconocida, número de argumentos, asignar a percepción o constante...) | `parser.py`, `check_semantic` de cada nodo |
| Errores de ejecución con línea (división por cero, variable sin asignar, dx/dy inválidos, tipos mezclados, texto donde va un número): la criatura muere y se registra | `ast_nodes.py`, `actions.py`, `simulator.py` |

### Mundo (sección 3)

| Requisito | Dónde |
|---|---|
| Casilla = terreno + como mucho un objeto o una criatura | `cell.py` |
| Terreno se pisa y se regenera; objeto no se pisa y desaparece en 0; criatura muere en 0 | `elements.py` |
| `.te` y `.ob` con `char` único; Grass y Rock con los valores base | `loaders.py`, `catalog.py`, `assets/` |
| `.map`: nombre + filas del mismo largo; char desconocido → se rechaza indicando char y línea | `loaders.py`, `MapLoader` |
| Objetos del mapa sobre el primer terreno declarado (Grass siempre primero) | `loaders.py`, `catalog.py` |
| attack / consume / reproduce sobre casilla adyacente; fuera del mapa no hacen nada | `world.py` |
| Muerte inmediata si un ataque deja la vida en 0 o menos | `world.py`, `attack_at` |
| Fin de tick: -1 vida y +1 edad, muertes, regeneración, objetos agotados | `simulator.py`, `end_of_tick` |
| Orden de turnos al azar en cada tick; un solo generador con semilla | `simulator.py`, `world.py` |
| Rugidos que se oyen en el tick siguiente | `world.py`, `perceptions.py` |
| Las crías juegan a partir del tick siguiente | `simulator.py`, `play_turns` (copia de la lista) |

### Aplicación (sección 4)

| Requisito | Dónde |
|---|---|
| Carga al arrancar en orden `.te`, `.ob`, `.map`, `.ins`; los errores se reportan y la app sigue | `loaders.py`, `ContentLoader` |
| Elegir mapa, colocar varias criaturas de una especie, quitarlas, no colocar sobre objeto o criatura | `gui/app.py` |
| Play, pausa, avanzar un tick, 3 velocidades (2, 10 y 30 ticks/s), reiniciar | `gui/app.py` |
| Durante la simulación no se puede tocar el mundo | `gui/app.py` (los clics solo funcionan en preparación) |
| Registro con errores de carga, errores de ejecución, rugidos y `say` | `utils/logger.py`, `gui/app.py` |
| Dibujar terrenos, objetos y especies desconocidos | `gui/colors.py` (color automático según el nombre o el orden de carga) |

## 5. Decisiones de diseño (sección 5 del enunciado)

- **Acciones:** clase abstracta `Action` y una subclase por acción (`MoveAction`, `AttackAction`...).
  Cada una valida sus argumentos y aplica su efecto. Añadir una acción es escribir una clase nueva
  y registrarla en `ACTIONS_REGISTRY`, sin tocar las demás.
- **AST:** jerarquía `ASTNode` → `ExpressionNode` (literal, variable, operación, llamada) y
  `StatementNode` (etiqueta, goto, if, asignación, acciones). Cada nodo sabe validarse
  (`check_semantic`) y evaluarse o ejecutarse.
- **Lo que vive en el mundo:** clase abstracta `Element` con `Terrain`, `WorldObject` y `Creature`.
  Todas tienen `take_damage` y `is_walkable`, pero cada una a su manera: el terreno no baja de 0,
  el objeto puede quedar agotado y a la criatura el golpe le quita vida. Por eso `attack_at`
  no necesita saber qué está golpeando: llama a `take_damage` y cada clase hace lo suyo.
- **Especificaciones vs. instancias:** cada `.te`/`.ob` produce una `TerrainSpec`/`ObjectSpec`
  (la plantilla) y cada casilla recibe una instancia propia con `spec.create()`, para que cada
  una tenga su propia reserva.
- **Percepciones:** un diccionario `nombre → método` en `Perceptions`. Leer una percepción es
  buscar el método y llamarlo; no hay un `if` por cada una de las 31.
- **Cargadores:** `KeyValueLoader` tiene la lectura común de `.te` y `.ob`; `TerrainLoader` y
  `ObjectLoader` solo dicen qué claves esperan y qué especificación construyen.
- **Mundo e interfaz separados:** `World` y `Simulator` no importan nada de tkinter. La ventana
  solo los usa. `main.py` demuestra que la simulación completa corre sin interfaz.

## 6. Rendimiento

Para llegar a 30 ticks por segundo hubo que optimizar dos cosas:

1. **Percepciones con caché por turno.** Las percepciones de "lo cercano" se calculaban cada vez
   que el programa las leía (`enemy_dist`, `enemy_dx` y `enemy_dy` hacían tres búsquedas). Como
   el enunciado dice que se rellenan al comienzo del turno y el mundo no cambia hasta la acción
   (que termina el turno), el resultado se guarda y se borra al empezar el turno siguiente.
   Además, aliados y enemigos se buscan en la lista de criaturas en vez de casilla por casilla.
   La simulación pasó de unos 46 ms a unos 5 ms por tick con 20 robots.
2. **Dibujado.** La rejilla se crea una sola vez y en cada tick solo se cambia el color de las
   casillas que cambian, sin bordes (el fondo negro hace de línea). El tick completo (simular y
   dibujar) quedó en unos 31 ms.

`random` no se guarda en la caché: da un número nuevo cada vez que se lee, como pide el enunciado.

## 7. Tests

Hay 101 tests con `unittest` en `src/tests/`:

| Archivo | Qué prueba |
|---|---|
| `test_parser.py` | cabecera, valores inválidos, errores de compilación, que compilen los ejemplos del profesor y nuestros robots |
| `test_expressions.py` | precedencia, división entera, comparaciones, lógicos, errores de tipos, `see`/`name` |
| `test_actions.py` | texto en acciones, `say`/`roar`, fin de archivo, 100 líneas, `wait` |
| `test_world_elements.py` | terrenos, objetos, criaturas y casillas |
| `test_loaders.py` | `.te`, `.ob`, `.map`, catálogo y carga completa con archivos rotos |
| `test_world.py` | acciones del mundo, `see`/`name`, percepciones, reglas del fin de tick, muerte por error, crías, semilla |
| `test_colors.py` | colores por especie y etiquetas de una o dos letras |

## 8. Limitaciones conocidas

- Si dos especies empiezan por las mismas dos letras (por ejemplo "Hobbit" y "Hobgoblin"), en el
  mapa se ven con la misma etiqueta, aunque con colores distintos.
- Con mapas muy grandes o cientos de criaturas, la velocidad x30 va algo más lenta de lo indicado.
- Si se cargan más de 12 especies desconocidas, los colores empiezan a repetirse.

## 9. Posibles extensiones

- Inspector de criatura al hacer clic (variables, vida, línea que ejecuta).
- Gráfica de población en tiempo real.
- Efecto propio de `EnergyField` (por ejemplo, curar 1 de vida por tick a quien está encima).
- Acciones nuevas en el lenguaje, por ejemplo `shoot(dx, dy, range, damage)` para atacar a distancia: bastaría con una subclase de `Action` registrada en `ACTIONS_REGISTRY`.
- Elegir la semilla desde la ventana para repetir una simulación.
