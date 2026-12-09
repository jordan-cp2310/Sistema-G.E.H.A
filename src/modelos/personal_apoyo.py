from src.modelos.validaciones import codigo_valido, texto_obligatorio, entero_positivo
from src.modelos.bloque_horario import disponible_en


class PersonalApoyo:
    def __init__(self, codigo, nombre, funcion, disponibilidad, horas_maximas, bloqueos=()):
        self.codigo = codigo_valido(codigo)
        self.nombre = texto_obligatorio(nombre, "Nombre del personal")
        self.funcion = texto_obligatorio(funcion, "Función")
        if not disponibilidad:
            raise ValueError("Define disponibilidad del personal de apoyo.")
        self.disponibilidad = disponibilidad
        self.bloqueos = tuple(bloqueos)
        self.horas_maximas = entero_positivo(horas_maximas, "Horas máximas")

    def cambiar_disponibilidad(self, disponibilidad):
        if not disponibilidad:
            raise ValueError("Define disponibilidad del personal de apoyo.")
        self.disponibilidad = disponibilidad

    def esta_disponible(self, bloque):
        return disponible_en(self.disponibilidad, bloque) and not any(
            pausa.se_cruza_con(bloque) for pausa in self.bloqueos
        )
