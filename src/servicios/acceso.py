"""Recibe repositorio, protección de claves y sesión desde fuera."""
from contextlib import nullcontext

from src.modelos.validaciones import codigo_valido, texto_obligatorio


class ServicioAcceso:
    def __init__(self, usuarios, seguridad, sesion, administracion=None, transaccion=nullcontext):
        self.usuarios = usuarios
        self.seguridad = seguridad
        self.sesion = sesion
        self.administracion = administracion
        self.transaccion = transaccion

    def necesita_configuracion(self):
        return not self.usuarios.hay_usuarios()

    def configurar_administrador(self, nombre, cuenta, clave):
        if not self.necesita_configuracion():
            raise ValueError("La configuración inicial ya fue completada.")
        self._crear(nombre, cuenta, clave, "administrador", inicial=True)

    def _crear(self, nombre, cuenta, clave, rol, inicial=False):
        nombre = texto_obligatorio(nombre, "Nombre")
        cuenta = texto_obligatorio(cuenta, "Cuenta").lower()
        protegida = self.seguridad.proteger(clave)
        self.usuarios.crear(nombre, cuenta, protegida, rol, inicial)

    def iniciar_sesion(self, cuenta, clave):
        self.sesion.cerrar()
        fila = self.usuarios.buscar(cuenta.strip())
        if fila is None or not fila["activo"]:
            raise ValueError("Cuenta o contraseña incorrecta, o cuenta desactivada.")
        if not self.seguridad.comprobar(clave, fila["clave_protegida"]):
            raise ValueError("Cuenta o contraseña incorrecta, o cuenta desactivada.")
        return self.sesion.abrir(fila)

    def crear_planificador(self, nombre, cuenta, clave):
        with self.transaccion():
            self.sesion.exigir("usuarios")
            self._crear(nombre, cuenta, clave, "planificador")
            self._auditar("Crear planificador", cuenta.strip().lower())

    def listar_planificadores(self):
        self.sesion.exigir("usuarios")
        return self.usuarios.listar_planificadores()

    def desactivar(self, codigo):
        with self.transaccion():
            self.sesion.exigir("usuarios")
            self.usuarios.desactivar(codigo)
            self._auditar("Desactivar cuenta", str(codigo))

    def cerrar_sesion(self):
        self.sesion.cerrar()


    def _auditar(self, accion, detalle):
        if self.administracion is not None:
            self.administracion.registrar(self.sesion.usuario.codigo, accion, detalle)










