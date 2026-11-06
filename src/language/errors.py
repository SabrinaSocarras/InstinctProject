

class InstinctError(Exception):
    """Base de todos los errores del lenguaje. Siempre lleva número de línea."""

    def __init__(self, message, line):
        super().__init__("Línea {}: {}".format(line, message))
        self.message = message
        self.line = line


class LexicalError(InstinctError):
    """Carácter inválido, string sin cerrar, entero mal formado."""


class SyntaxError(InstinctError):
    """Token inesperado, expresión mal formada, línea que no encaja en ninguna forma."""


class SemanticError(InstinctError):
    """Etiqueta inexistente o duplicada, argumentos incorrectos, asignar a percepción."""


class InstinctRuntimeError(InstinctError):
    """División por cero, variable no asignada, tipos mezclados, dx/dy inválidos."""