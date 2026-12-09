"""Contrato de salida que utiliza la planificación, independiente del proveedor de PDF."""
from abc import ABC, abstractmethod


class ExportadorHorario(ABC):
    @abstractmethod
    def exportar(self, ruta, horario, sesiones, filtros, configuracion):
        """Escribe la consulta semanal en un archivo."""
