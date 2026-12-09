from src.modelos.validaciones import codigo_valido, texto_obligatorio


class Facultad:
    def __init__(self, codigo, nombre):
        self.codigo = codigo_valido(codigo)
        self.cambiar_nombre(nombre)

    def cambiar_nombre(self, nombre):
        self.nombre = texto_obligatorio(nombre, "Nombre de facultad")
