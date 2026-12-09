from src.modelos.validaciones import codigo_valido, texto_obligatorio


class Carrera:
    def __init__(self, codigo, nombre, facultad, materias):
        self.codigo = codigo_valido(codigo)
        self.nombre = texto_obligatorio(nombre, "Nombre de carrera")
        self.facultad = facultad
        self.materias = materias

    def cambiar_nombre(self, nombre):
        self.nombre = texto_obligatorio(nombre, "Nombre de carrera")

    def agregar_materia(self, materia):
        if materia not in self.materias:
            self.materias.append(materia)

    def quitar_materia(self, materia):
        self.materias.remove(materia)
