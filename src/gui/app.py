import tkinter as tk

from ..utils.logger import Logger
from ..world.loaders import ContentLoader
from ..world.simulator import Simulator
from ..world.world import World
from . import colors

SEED = 42

#milisegundos entre tick y tick para cada velocidad (seccion 4.1: al menos tres)
SPEEDS = {
    "x2": 500,     # 2 ticks por segundo
    "x10": 100,    # 10 ticks por segundo
    "x30": 33,     # unos 30 ticks por segundo
}

#fases de la aplicacion
SETUP = "setup"        # preparacion: se elige mapa y se colocan criaturas
RUNNING = "running"    # la simulacion avanza sola
PAUSED = "paused"      # la simulacion esta parada, se puede avanzar de a un tick


#ventana principal: centro de control de nexus-7
#la interfaz solo usa World y Simulator, no cambia nada de ellos
class App:

    def __init__(self, assets_dir):
        self.root = tk.Tk()
        self.root.title("PABRINA // Centro de control")
        self.root.configure(bg=colors.BACKGROUND)

        self.logger = Logger()
        self.log_shown = 0          # cuantos mensajes del logger ya se pintaron en pantalla

        #carga de archivos al arrancar (seccion 4.1)
        self.content = ContentLoader(assets_dir).load_all()
        for error in self.content.errors:
            self.logger.log("ERROR DE CARGA: " + error)

        #color y letra de cada especie cargada (se calculan una vez, al arrancar)
        species_names = list(self.content.programs)
        self.species_colors = colors.assign_species_colors(species_names)
        self.species_labels = colors.make_species_labels(species_names)

        self.world = None
        self.simulator = None
        self.phase = SETUP
        self.delay = SPEEDS["x2"]
        self.timer = None           # el "after" pendiente mientras corre la simulacion
        self.cell_size = 24
        self.placements = []        # (especie, x, y) colocadas a mano, para reiniciar

        self.build_header()
        self.build_body()
        self.build_log()

        if len(self.content.maps) > 0:
            self.map_var.set(list(self.content.maps)[0])
            self.new_world()
        else:
            self.logger.log("No hay ningún mapa cargado")

        self.refresh()

    def run(self):
        self.root.mainloop()

    # --- Construccion de la ventana ---

    def build_header(self):
        header = tk.Frame(self.root, bg=colors.BACKGROUND)
        header.pack(fill="x", padx=10, pady=(10, 0))

        title = tk.Label(header, text="> NEXUS-7 :: SISTEMA DE OBSERVACIÓN", font=colors.FONT_TITLE,
                        bg=colors.BACKGROUND, fg=colors.TEXT)
        title.pack(side="left")

        self.phase_label = tk.Label(header, text="", font=colors.FONT_BOLD,
                                    bg=colors.BACKGROUND, fg=colors.ALERT)
        self.phase_label.pack(side="right")

    def build_body(self):
        body = tk.Frame(self.root, bg=colors.BACKGROUND)
        body.pack(fill="both", expand=True, padx=10, pady=10)

        #izquierda: selector de mapa y la rejilla
        left = self.make_panel(body, "MAPA")
        left.pack(side="left", fill="both", expand=True)

        self.map_var = tk.StringVar()
        map_names = list(self.content.maps)
        if len(map_names) == 0:
            map_names = ["(sin mapas)"]
        self.map_menu = tk.OptionMenu(left, self.map_var, *map_names, command=self.on_map_selected)
        self.style_menu(self.map_menu)
        self.map_menu.pack(anchor="w", padx=8, pady=(0, 6))

        self.canvas = tk.Canvas(left, bg=colors.BACKGROUND, highlightthickness=1,
                                highlightbackground=colors.BORDER)
        self.canvas.pack(padx=8, pady=(0, 8))
        self.canvas.bind("<Button-1>", self.on_left_click)
        self.canvas.bind("<Button-3>", self.on_right_click)

        #derecha: especies, controles y estadisticas
        right = tk.Frame(body, bg=colors.BACKGROUND)
        right.pack(side="right", fill="y", padx=(10, 0))

        self.build_species_panel(right)
        self.build_controls_panel(right)
        self.build_stats_panel(right)

    def build_species_panel(self, parent):
        panel = self.make_panel(parent, "ESPECIES")
        panel.pack(fill="x")

        self.species_var = tk.StringVar()
        species_names = list(self.content.programs)
        if len(species_names) > 0:
            self.species_var.set(species_names[0])

        for species in species_names:
            #el texto hace de leyenda: color, letra que sale en el mapa y nombre
            text = "● " + self.species_labels[species].ljust(3) + species
            button = tk.Radiobutton(panel, text=text, variable=self.species_var, value=species,
                                    font=colors.FONT, bg=colors.PANEL, fg=self.species_colors[species],
                                    selectcolor=colors.BACKGROUND, activebackground=colors.PANEL,
                                    activeforeground=colors.TEXT, anchor="w")
            button.pack(fill="x", padx=8)

        help_text = "clic izq: colocar\nclic der: quitar"
        tk.Label(panel, text=help_text, font=colors.FONT, bg=colors.PANEL, fg=colors.TEXT_DIM,
                justify="left").pack(anchor="w", padx=8, pady=(4, 8))

    def build_controls_panel(self, parent):
        panel = self.make_panel(parent, "CONTROL DEL TIEMPO")
        panel.pack(fill="x", pady=(10, 0))

        row1 = tk.Frame(panel, bg=colors.PANEL)
        row1.pack(fill="x", padx=8)
        self.play_button = self.make_button(row1, "▶ PLAY", self.on_play)
        self.play_button.pack(side="left", padx=(0, 4))
        self.pause_button = self.make_button(row1, "❚❚ PAUSA", self.on_pause)
        self.pause_button.pack(side="left", padx=(0, 4))
        self.step_button = self.make_button(row1, "▶| 1 TICK", self.on_step)
        self.step_button.pack(side="left")

        row2 = tk.Frame(panel, bg=colors.PANEL)
        row2.pack(fill="x", padx=8, pady=(6, 0))
        tk.Label(row2, text="VELOCIDAD:", font=colors.FONT, bg=colors.PANEL,
                fg=colors.TEXT_DIM).pack(side="left")
        self.speed_buttons = {}
        self.speed_buttons["x2"] = self.make_button(row2, "x2", self.on_speed_x2)
        self.speed_buttons["x10"] = self.make_button(row2, "x10", self.on_speed_x10)
        self.speed_buttons["x30"] = self.make_button(row2, "x30", self.on_speed_x30)
        for name in SPEEDS:
            self.speed_buttons[name].pack(side="left", padx=(4, 0))

        self.reset_button = self.make_button(panel, "⟲ REINICIAR", self.on_reset)
        self.reset_button.pack(fill="x", padx=8, pady=8)

    def build_stats_panel(self, parent):
        panel = self.make_panel(parent, "ESTADO")
        panel.pack(fill="both", expand=True, pady=(10, 0))

        self.stats_label = tk.Label(panel, text="", font=colors.FONT, bg=colors.PANEL,
                                    fg=colors.TEXT, justify="left", anchor="nw")
        self.stats_label.pack(fill="both", expand=True, padx=8, pady=(0, 8))

    def build_log(self):
        panel = self.make_panel(self.root, "REGISTRO")
        panel.pack(fill="x", padx=10, pady=(0, 10))

        self.log_text = tk.Text(panel, height=7, font=colors.FONT, bg=colors.BACKGROUND,
                                fg=colors.TEXT, insertbackground=colors.TEXT, relief="flat",
                                state="disabled", wrap="word")
        scrollbar = tk.Scrollbar(panel, command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y", padx=(0, 8), pady=(0, 8))
        self.log_text.pack(fill="x", padx=(8, 0), pady=(0, 8))

        #colores para distintos tipos de mensaje
        self.log_text.tag_configure("error", foreground="#ff5252")
        self.log_text.tag_configure("roar", foreground=colors.ALERT)
        self.log_text.tag_configure("death", foreground=colors.TEXT_DIM)

    #un recuadro con borde verde y un titulo, como los paneles de un centro de control
    def make_panel(self, parent, title):
        panel = tk.Frame(parent, bg=colors.PANEL, highlightthickness=1,
                        highlightbackground=colors.BORDER)
        tk.Label(panel, text="[ " + title + " ]", font=colors.FONT_BOLD, bg=colors.PANEL,
                fg=colors.TEXT).pack(anchor="w", padx=8, pady=(6, 4))
        return panel

    def make_button(self, parent, text, command):
        return tk.Button(parent, text=text, command=command, font=colors.FONT_BOLD,
                        bg=colors.BACKGROUND, fg=colors.TEXT, activebackground=colors.BORDER,
                        activeforeground=colors.BACKGROUND, relief="solid", bd=1,
                        disabledforeground=colors.TEXT_DIM)

    def style_menu(self, menu):
        menu.configure(font=colors.FONT, bg=colors.BACKGROUND, fg=colors.TEXT,
                    activebackground=colors.BORDER, highlightthickness=0, relief="solid", bd=1)
        menu["menu"].configure(font=colors.FONT, bg=colors.BACKGROUND, fg=colors.TEXT)

    # --- Mundo ---

    #crea un mundo nuevo con el mapa elegido y vuelve a colocar las criaturas guardadas
    def new_world(self):
        map_name = self.map_var.get()
        if map_name not in self.content.maps:
            return
        map_spec = self.content.maps[map_name]

        self.world = World(map_spec, self.content.catalog, seed=SEED, logger=self.logger)
        self.simulator = Simulator(self.world)

        for species, x, y in self.placements:
            self.world.add_creature(self.content.programs[species], x, y)

        #el tamano de la casilla se ajusta para que el mapa quepa en unos 680x380
        #(asi la ventana entra en una pantalla de portatil)
        size = min(680 // map_spec.width, 380 // map_spec.height)
        if size > 32:
            size = 32
        if size < 8:
            size = 8
        self.cell_size = size
        self.canvas.configure(width=map_spec.width * size, height=map_spec.height * size)
        self.build_grid()

    #crea los cuadrados del terreno una sola vez por mundo
    #en cada tick solo se les cambia el color (crearlos de nuevo cada vez era muy lento)
    def build_grid(self):
        self.canvas.delete("all")
        self.grid_ids = []        # grid_ids[y][x] = id del cuadrado en el canvas
        self.grid_colors = []     # el color que tiene ahora, para no cambiarlo si es el mismo
        size = self.cell_size
        for y in range(self.world.height):
            id_row = []
            color_row = []
            for x in range(self.world.width):
                #1 pixel mas pequeno y sin borde: el fondo negro hace de linea de la rejilla
                #(dibujar el borde de cada cuadrado hacia el doble de lento el canvas)
                square = self.canvas.create_rectangle(x * size, y * size, (x + 1) * size - 1, (y + 1) * size - 1,
                                                    fill=colors.BACKGROUND, outline="")
                id_row.append(square)
                color_row.append(colors.BACKGROUND)
            self.grid_ids.append(id_row)
            self.grid_colors.append(color_row)

    # --- Eventos: preparacion ---

    def on_map_selected(self, map_name):
        #cambiar de mapa borra las criaturas colocadas (podrian caer sobre una roca)
        self.placements = []
        self.new_world()
        self.logger.log("Mapa seleccionado: " + map_name)
        self.refresh()

    #convierte el punto del clic en la casilla (x, y) del mapa
    def cell_at(self, event):
        x = event.x // self.cell_size
        y = event.y // self.cell_size
        return x, y

    def on_left_click(self, event):
        #solo se pueden colocar criaturas en la fase de preparacion (seccion 4.1)
        if self.phase != SETUP or self.world is None:
            return
        species = self.species_var.get()
        if species not in self.content.programs:
            return

        x, y = self.cell_at(event)
        if not self.world.in_bounds(x, y):
            return
        if not self.world.get_cell(x, y).is_empty():
            #no se puede colocar sobre un objeto ni sobre otra criatura
            return

        self.world.add_creature(self.content.programs[species], x, y)
        self.placements.append((species, x, y))
        self.refresh()

    def on_right_click(self, event):
        if self.phase != SETUP or self.world is None:
            return
        x, y = self.cell_at(event)
        if not self.world.in_bounds(x, y):
            return
        creature = self.world.get_cell(x, y).get_creature()
        if creature is None:
            return

        self.world.remove_creature(creature)
        self.placements.remove((creature.species, x, y))
        self.refresh()

    # --- Eventos: control del tiempo ---

    def on_play(self):
        if self.world is None or self.phase == RUNNING:
            return
        if self.phase == SETUP:
            self.logger.log("=== SIMULACIÓN INICIADA (semilla " + str(SEED) + ") ===")
        self.phase = RUNNING
        self.schedule_tick()
        self.refresh()

    def on_pause(self):
        if self.phase != RUNNING:
            return
        self.phase = PAUSED
        self.cancel_tick()
        self.refresh()

    def on_step(self):
        if self.world is None or self.phase == RUNNING:
            return
        if self.phase == SETUP:
            self.logger.log("=== SIMULACIÓN INICIADA (semilla " + str(SEED) + ") ===")
        self.phase = PAUSED
        self.simulator.step()
        self.refresh()

    def on_reset(self):
        #vuelve a la preparacion con el mismo mapa y las mismas criaturas colocadas
        self.cancel_tick()
        self.phase = SETUP
        self.new_world()
        self.logger.log("=== REINICIO: de vuelta a la preparación ===")
        self.refresh()

    def on_speed_x2(self):
        self.set_speed("x2")

    def on_speed_x10(self):
        self.set_speed("x10")

    def on_speed_x30(self):
        self.set_speed("x30")

    def set_speed(self, name):
        self.delay = SPEEDS[name]
        self.refresh()

    # --- Bucle de la simulacion ---

    #tkinter no deja usar un while (congelaria la ventana): con "after" se le pide
    #que llame a on_timer dentro de unos milisegundos, y on_timer se vuelve a pedir a si mismo
    def schedule_tick(self):
        self.timer = self.root.after(self.delay, self.on_timer)

    def cancel_tick(self):
        if self.timer is not None:
            self.root.after_cancel(self.timer)
            self.timer = None

    def on_timer(self):
        self.timer = None
        if self.phase != RUNNING:
            return
        self.simulator.step()
        self.refresh()
        self.schedule_tick()

    # --- Dibujo ---

    def refresh(self):
        self.draw_world()
        self.update_stats()
        self.update_log()
        self.update_buttons()

    def draw_world(self):
        if self.world is None:
            return

        #los objetos y las criaturas se borran y se vuelven a dibujar (son pocos),
        #todos llevan la etiqueta "moving" para poder borrarlos juntos
        self.canvas.delete("moving")
        size = self.cell_size

        #quien rugio en el ultimo tick: se le dibuja un anillo amarillo
        roarers = []
        for roarer, x, y, text in self.world.roars_last_tick:
            roarers.append(roarer)

        for y in range(self.world.height):
            for x in range(self.world.width):
                cell = self.world.get_cell(x, y)
                x1 = x * size
                y1 = y * size
                x2 = x1 + size
                y2 = y1 + size

                #terreno: mas oscuro cuanta menos reserva le queda
                terrain = cell.terrain
                fraction = 1
                if terrain.spec.resource_max > 0:
                    fraction = terrain.reserve / terrain.spec.resource_max
                color = colors.darken(colors.terrain_color(terrain.name), fraction)
                if color != self.grid_colors[y][x]:
                    self.canvas.itemconfigure(self.grid_ids[y][x], fill=color)
                    self.grid_colors[y][x] = color

                obj = cell.get_object()
                if obj is not None:
                    gap = size // 6
                    self.canvas.create_rectangle(x1 + gap, y1 + gap, x2 - gap, y2 - gap,
                                                fill=colors.object_color(obj.name), outline="", tags="moving")

                creature = cell.get_creature()
                if creature is not None:
                    gap = size // 8
                    self.canvas.create_oval(x1 + gap, y1 + gap, x2 - gap, y2 - gap,
                                            fill=self.species_colors[creature.species], outline="",
                                            tags="moving")
                    if size >= 14:
                        label = self.species_labels[creature.species]
                        #con dos letras la fuente es mas pequena para que quepa en la bolita
                        font_size = size // 2
                        if len(label) > 1:
                            font_size = size // 3
                        self.canvas.create_text((x1 + x2) // 2, (y1 + y2) // 2, text=label,
                                                fill=colors.BACKGROUND, font=("Consolas", font_size, "bold"),
                                                tags="moving")
                    if creature in roarers:
                        self.canvas.create_oval(x1, y1, x2, y2, outline=colors.ALERT, width=2, tags="moving")

    def update_stats(self):
        if self.world is None:
            self.stats_label.configure(text="sin mundo")
            return

        #cuantas quedan de cada especie (las cargadas aparecen aunque tengan 0)
        counts = {}
        for species in self.content.programs:
            counts[species] = 0
        for creature in self.world.creatures:
            if creature.species not in counts:
                counts[creature.species] = 0
            counts[creature.species] += 1

        lines = []
        lines.append("TICK      " + str(self.world.tick))
        lines.append("SEMILLA   " + str(SEED))
        lines.append("VELOCIDAD " + str(1000 // self.delay) + " ticks/s")
        lines.append("ROBOTS    " + str(len(self.world.creatures)))
        lines.append("")
        lines.append("POBLACIÓN")
        for species in counts:
            lines.append("  " + species.ljust(10) + str(counts[species]))
        self.stats_label.configure(text="\n".join(lines))

    #anade al panel solo los mensajes nuevos del logger
    def update_log(self):
        messages = self.logger.messages
        if self.log_shown == len(messages):
            return

        self.log_text.configure(state="normal")
        while self.log_shown < len(messages):
            message = messages[self.log_shown]
            tag = ""
            if "ERROR" in message or "error" in message:
                tag = "error"
            elif "ruge" in message:
                tag = "roar"
            elif "murió" in message or "mató" in message:
                tag = "death"
            self.log_text.insert("end", "> " + message + "\n", tag)
            self.log_shown += 1

        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    #activa o desactiva botones segun la fase
    def update_buttons(self):
        if self.phase == SETUP:
            self.phase_label.configure(text="[ PREPARACIÓN ]")
            self.map_menu.configure(state="normal")
        elif self.phase == RUNNING:
            self.phase_label.configure(text="[ EN EJECUCIÓN ]")
            self.map_menu.configure(state="disabled")
        else:
            self.phase_label.configure(text="[ PAUSA ]")
            self.map_menu.configure(state="disabled")

        if self.phase == RUNNING:
            self.play_button.configure(state="disabled")
            self.pause_button.configure(state="normal")
            self.step_button.configure(state="disabled")
        else:
            self.play_button.configure(state="normal")
            self.pause_button.configure(state="disabled")
            self.step_button.configure(state="normal")

        #la velocidad elegida se ve "encendida"
        for name in SPEEDS:
            if SPEEDS[name] == self.delay:
                self.speed_buttons[name].configure(bg=colors.TEXT, fg=colors.BACKGROUND)
            else:
                self.speed_buttons[name].configure(bg=colors.BACKGROUND, fg=colors.TEXT)
