#interfaz visual de nexus-7
#uso:  py app.py
#(para la simulacion en la terminal, sin ventana: py main.py)

from src.gui.app import App

ASSETS = "assets"

if __name__ == "__main__":
    App(ASSETS).run()
