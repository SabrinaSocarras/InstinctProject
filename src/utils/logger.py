#registro (logs) de la aplicacion: errores de carga, errores de ejecucion,
#lo que dicen las criaturas con say, etc.
#guarda los mensajes en una lista para que la interfaz los pueda mostrar,
#y si echo es True tambien los imprime en la terminal
class Logger:

    def __init__(self, echo=False):
        self.messages = []
        self.echo = echo

    def log(self, text):
        self.messages.append(text)
        if self.echo:
            print(text)
