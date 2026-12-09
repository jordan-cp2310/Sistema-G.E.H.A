class BandejaSQLite:
    def __init__(self, conexion):
        self.conexion = conexion

    def administradores(self, evento):
        self._entregar(evento, "administrador")

    def planificadores(self, evento):
        self._entregar(evento, "planificador")

    def _entregar(self, evento, rol):
        self.conexion.cambiar(
            """INSERT INTO notificaciones(usuario, horario, estado, fecha)
               SELECT codigo, ?, ?, ? FROM usuarios WHERE activo=1 AND rol=?
               AND (rol='administrador' OR COALESCE(facultad, '')='' OR facultad=?)""",
            (evento.codigo, evento.estado, evento.fecha, rol, evento.facultad),
        )

    def listar(self, usuario):
        return self.conexion.consultar(
            "SELECT horario, estado, fecha FROM notificaciones WHERE usuario=? ORDER BY id DESC",
            (usuario,),
        )
