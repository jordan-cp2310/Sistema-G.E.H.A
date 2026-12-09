"""Estado y permisos compartidos, inyectados en los servicios."""
from src.servicios.creacion_usuarios import creadores_por_rol


class Sesion:
    def __init__(self, usuarios, creadores=None):
        self.usuarios = usuarios
        self._creadores = creadores if creadores is not None else creadores_por_rol()
        self.usuario = None

    def abrir(self, fila):
        creador = self._creadores.get(fila["rol"])
        if creador is None:
            self.cerrar()
            raise ValueError("El rol de la cuenta no está configurado.")
        self.usuario = creador.desde_registro(fila)
        return self.usuario

    def cerrar(self):
        self.usuario = None

    def exigir(self, modulo):
        if self.usuario is not None:
            fila = self.usuarios.obtener(self.usuario.codigo)
            if fila is None:
                self.cerrar()
            else:
                self.abrir(fila)
        if self.usuario is None or not self.usuario.permite(modulo):
            raise PermissionError("Tu cuenta no tiene permiso para esta operación.")
