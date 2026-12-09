from src.modelos.validaciones import codigo_valido, texto_obligatorio, entero_positivo
from src.modelos.bloque_horario import disponible_en


class Profesor:
    def __init__(self, codigo, nombre, materias, disponibilidad, horas_maximas, bloqueos=()):
        self.codigo = codigo_valido(codigo)
        self.nombre = texto_obligatorio(nombre, "Nombre de profesor")
        if not disponibilidad:
            raise ValueError("El profesor necesita disponibilidad.")
        self.materias = materias
        self.disponibilidad = disponibilidad
        self.bloqueos = tuple(bloqueos)
        self.horas_maximas = entero_positivo(horas_maximas, "Horas máximas")

    def agregar_materia(self, materia):
        if materia not in self.materias:
            self.materias.append(materia)

    def cambiar_disponibilidad(self, disponibilidad):
        if not disponibilidad:
            raise ValueError("Define disponibilidad del profesor.")
        self.disponibilidad = disponibilidad

    def puede_dar_materia(self, materia):
        return materia in self.materias

    def esta_disponible(self, bloque):
        return disponible_en(self.disponibilidad, bloque) and not any(
            pausa.se_cruza_con(bloque) for pausa in self.bloqueos
        )
