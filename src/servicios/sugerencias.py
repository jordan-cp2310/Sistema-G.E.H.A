"""Strategy: el planificador elige qué dato conservar primero al sugerir opciones."""
from abc import ABC, abstractmethod
from itertools import product

from src.modelos.bloque_horario import DIAS, minutos


class PrioridadSugerencia(ABC):
    @abstractmethod
    def orden(self, propuesta, profesor, bloque):
        """Devuelve la prioridad de una alternativa frente a la propuesta original."""


class ConservarDocente(PrioridadSugerencia):
    def orden(self, propuesta, profesor, bloque):
        return (profesor.codigo != propuesta["profesor"],
                bloque.codigo != propuesta["bloque_horario"])


class ConservarBloque(PrioridadSugerencia):
    def orden(self, propuesta, profesor, bloque):
        return (bloque.codigo != propuesta["bloque_horario"],
                profesor.codigo != propuesta["profesor"])


class PrimerBloqueDisponible(PrioridadSugerencia):
    def orden(self, propuesta, profesor, bloque):
        return (DIAS.index(bloque.dia), minutos(bloque.inicio))


class Sugerencias:
    def __init__(self, estrategias):
        self.estrategias = estrategias

    def sugerir(self, datos, clase, horario, existentes, profesores, aulas, bloques, prioridad, limite=8):
        estrategia = self.estrategias.get(prioridad)
        if estrategia is None:
            raise ValueError("Selecciona una prioridad de sugerencias.")
        opciones = []
        for profesor, aula, bloque in product(profesores, aulas, bloques):
            orden = estrategia.orden(datos, profesor, bloque)
            orden += (aula.codigo != datos["aula"], DIAS.index(bloque.dia),
                      minutos(bloque.inicio), profesor.codigo, aula.codigo, bloque.codigo)
            opciones.append((orden, profesor, aula, bloque))
        opciones.sort(key=orden_opcion)
        resultado = []
        for orden, profesor, aula, bloque in opciones:
            if (profesor.codigo, aula.codigo, bloque.codigo) == (datos["profesor"], datos["aula"], datos["bloque_horario"]):
                continue
            clase.cambiar_profesor(profesor)
            clase.cambiar_aula(aula)
            clase.cambiar_bloque(bloque)
            try:
                horario.validar_asignacion(clase, existentes)
            except ValueError:
                continue
            resultado.append({"profesor": profesor.codigo, "aula": aula.codigo, "bloque_horario": bloque.codigo,
                              "dia": bloque.dia, "inicio": bloque.inicio, "fin": bloque.fin})
            if len(resultado) == limite:
                break
        return resultado


def orden_opcion(opcion):
    return opcion[0]
