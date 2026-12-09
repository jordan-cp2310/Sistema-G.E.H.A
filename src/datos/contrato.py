"""Contrato mínimo que permite cambiar el almacenamiento en las pruebas."""
from abc import ABC, abstractmethod


class Repositorio(ABC):
    @abstractmethod
    def listar(self):
        pass

    @abstractmethod
    def obtener(self, codigo):
        pass

    @abstractmethod
    def guardar(self, datos, codigo_anterior=None):
        pass

    @abstractmethod
    def eliminar(self, codigo):
        pass
