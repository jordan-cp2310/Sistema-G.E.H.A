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

    def listar_facultades(self):
        self.sesion.exigir("usuarios")
        return self.usuarios.listar_facultades()

    def asignar_facultad(self, codigo, facultad):
        with self.transaccion():
            self.sesion.exigir("usuarios")
            facultad = codigo_valido(facultad)
            if not any(fila["codigo"] == facultad for fila in self.usuarios.listar_facultades()):
                raise ValueError("Selecciona una facultad registrada.")
            self.usuarios.asignar_facultad(codigo, facultad)
            self._auditar("Asignar facultad", f"Cuenta {codigo} → {facultad}")

    def cambiar_permisos(self, codigo, aprobar, exportar):
        with self.transaccion():
            self.sesion.exigir("usuarios")
            self.usuarios.cambiar_permisos(codigo, aprobar, exportar)
            self._auditar("Cambiar permisos", f"Cuenta {codigo}: aprobar={aprobar}, exportar={exportar}")

    def cambiar_clave(self, anterior, nueva):
        with self.transaccion():
            actual = self.sesion.usuario
            if actual is None:
                raise PermissionError("Inicia sesión para cambiar tu contraseña.")
            fila = self.usuarios.obtener(actual.codigo)
            if not fila or not fila["activo"] or not self.seguridad.comprobar(anterior, fila["clave_protegida"]):
                raise ValueError("La contraseña actual es incorrecta o la cuenta está desactivada.")
            self.usuarios.cambiar_clave(actual.codigo, self.seguridad.proteger(nueva))
            self._auditar("Cambiar contraseña", actual.cuenta)

    def restablecer_clave(self, codigo, nueva):
        with self.transaccion():
            self.sesion.exigir("usuarios")
            fila = self.usuarios.obtener(codigo)
            if fila is None or fila["rol"] != "planificador":
                raise ValueError("Selecciona una cuenta de planificador.")
            self.usuarios.cambiar_clave(codigo, self.seguridad.proteger(nueva))
            self._auditar("Restablecer contraseña", fila["cuenta"])

    def configuracion(self):
        self.sesion.exigir("usuarios")
        return self.administracion.leer_configuracion()

    def cambiar_configuracion(self, institucion, campus):
        with self.transaccion():
            self.sesion.exigir("usuarios")
            institucion = texto_obligatorio(institucion, "Institución")
            campus = texto_obligatorio(campus, "Campus")
            self.administracion.guardar_configuracion(institucion, campus)
            self._auditar("Cambiar configuración", f"{institucion} / {campus}")

    def bitacora(self):
        self.sesion.exigir("usuarios")
        return self.administracion.listar_bitacora()

    def guardar_copia(self, ruta):
        self.sesion.exigir("usuarios")
        self.administracion.guardar_copia(ruta)
        self._auditar("Crear respaldo", "Copia local guardada")

    def recuperar_copia(self, ruta):
        self.sesion.exigir("usuarios")
        self.administracion.recuperar_copia(ruta)
        self.cerrar_sesion()
        self.administracion.registrar(None, "Recuperar respaldo", "Base local restaurada")
