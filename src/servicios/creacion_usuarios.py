"""Factory Method: cada creador concreto decide qué Usuario construir."""
from abc import ABC, abstractmethod

from src.modelos.usuario import Administrador, PlanificadorAcademico


class CreadorUsuario(ABC):
    def desde_registro(self, fila):
        return self.crear(fila["codigo"], fila["nombre"], fila["cuenta"], fila["activo"], fila)

    @abstractmethod
    def crear(self, codigo, nombre, cuenta, activo, permisos):
        """Construye el usuario correspondiente al creador."""


class CreadorAdministrador(CreadorUsuario):
    def crear(self, codigo, nombre, cuenta, activo, permisos):
        return Administrador(codigo, nombre, cuenta, activo)


class CreadorPlanificador(CreadorUsuario):
    def crear(self, codigo, nombre, cuenta, activo, permisos):
        return PlanificadorAcademico(codigo, nombre, cuenta, activo, permisos.get("puede_aprobar", True),
                                     permisos.get("puede_exportar", True), permisos.get("facultad"))


def creadores_por_rol():
    return {"administrador": CreadorAdministrador(), "planificador": CreadorPlanificador()}
