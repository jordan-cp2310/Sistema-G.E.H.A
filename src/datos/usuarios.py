"""Persistencia de cuentas, sin política de permisos ni criptografía."""


class RepositorioUsuariosSQLite:
    def __init__(self, conexion):
        self.conexion = conexion

    def hay_usuarios(self):
        return bool(self.conexion.consultar("SELECT codigo FROM usuarios LIMIT 1"))

    def buscar(self, cuenta):
        filas = self.conexion.consultar("SELECT * FROM usuarios WHERE cuenta=?", (cuenta,))
        return filas[0] if filas else None

    def obtener(self, codigo):
        filas = self.conexion.consultar("SELECT * FROM usuarios WHERE codigo=?", (codigo,))
        return filas[0] if filas else None

    def crear(self, nombre, cuenta, protegida, rol, inicial=False):
        with self.conexion.transaccion():
            if inicial and self.hay_usuarios():
                raise ValueError("El administrador inicial ya existe.")
            self.conexion.cambiar(
                "INSERT INTO usuarios(nombre,cuenta,clave_protegida,rol) VALUES(?,?,?,?)",
                (nombre, cuenta, protegida, rol))

    def listar_planificadores(self):
        return self.conexion.consultar("""
            SELECT codigo,nombre,cuenta,activo,puede_aprobar,puede_exportar,
                   COALESCE(facultad, '') AS facultad FROM usuarios
            WHERE rol='planificador' ORDER BY nombre
        """)

    def listar_facultades(self):
        return self.conexion.consultar("SELECT codigo,nombre FROM facultades ORDER BY nombre")

    def asignar_facultad(self, codigo, facultad):
        if not self.conexion.cambiar(
                "UPDATE usuarios SET facultad=? WHERE codigo=? AND rol='planificador'", (facultad, codigo)):
            raise ValueError("Selecciona una cuenta de planificador.")

    def cambiar_permisos(self, codigo, aprobar, exportar):
        cambios = self.conexion.cambiar(
            "UPDATE usuarios SET puede_aprobar=?, puede_exportar=? WHERE codigo=? AND rol='planificador'",
            (int(aprobar), int(exportar), codigo))
        if cambios == 0:
            raise ValueError("Selecciona una cuenta de planificador.")

    def cambiar_clave(self, codigo, protegida):
        if not self.conexion.cambiar("UPDATE usuarios SET clave_protegida=? WHERE codigo=?", (protegida, codigo)):
            raise ValueError("La cuenta ya no existe.")

    def desactivar(self, codigo):
        cambios = self.conexion.cambiar("UPDATE usuarios SET activo=0 WHERE codigo=? AND rol='planificador'", (codigo,))
        if cambios == 0:
            raise ValueError("Selecciona una cuenta de planificador.")
