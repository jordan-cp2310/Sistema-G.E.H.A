from src.modelos.aula import Aula
from src.modelos.validaciones import entero_positivo, texto_obligatorio


class Laboratorio(Aula):
    tipo = "laboratorio"

    def __init__(self, codigo, nombre, capacidad, ubicacion, equipos, bloqueos, tipo, puestos_disponibles):
        super().__init__(codigo, nombre, capacidad, ubicacion, equipos, bloqueos)
        self.tipo_laboratorio = texto_obligatorio(tipo, "Tipo de laboratorio")
        self.cambiar_puestos(puestos_disponibles)

    def cambiar_puestos(self, puestos):
        self.puestos_disponibles = entero_positivo(puestos, "Puestos disponibles")

    def tiene_cupo(self, cantidad):
        return cantidad <= self.capacidad and cantidad <= self.puestos_disponibles

    def sirve_para_clase(self, clase):
        return self.tiene_cupo(clase.paralelo.cantidad_estudiantes) and self._cumple_recursos(clase)
