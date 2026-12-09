"""Builder usado al crear o reconstruir una Materia desde el catálogo."""
from src.modelos.materia import Materia


class MateriaBuilder:
    def __init__(self):
        self._datos = {}

    def con_identidad(self, codigo, nombre):
        self._datos.update(codigo=codigo, nombre=nombre)
        return self

    def de_nivel(self, nivel):
        self._datos["nivel"] = nivel
        return self

    def con_horas(self, teoria, practica):
        self._datos.update(horas_teoria=teoria, horas_practica=practica)
        return self

    def construir(self):
        if len(self._datos) != 5:
            raise ValueError("Completa el código, nombre, nivel y horas de la materia.")
        materia = Materia(**self._datos)
        self._datos.clear()
        return materia
