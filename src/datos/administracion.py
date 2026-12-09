"""Configuración, bitácora y copias de la base local."""
import os
import sqlite3
import tempfile
from contextlib import closing
from pathlib import Path

from src.datos.esquema import CAMPOS


class AdministracionSQLite:
    def __init__(self, conexion):
        self.conexion = conexion

    def registrar(self, usuario, accion, detalle):
        self.conexion.cambiar("INSERT INTO bitacora(usuario,accion,detalle) VALUES(?,?,?)",
                              (usuario, accion, detalle))

    def listar_bitacora(self):
        return self.conexion.consultar("""
            SELECT b.id AS codigo, datetime(b.fecha,'localtime') AS fecha, COALESCE(u.cuenta,'Sistema') AS cuenta,
                   b.accion, b.detalle FROM bitacora b LEFT JOIN usuarios u ON u.codigo=b.usuario
            ORDER BY b.id DESC LIMIT 300
        """)

    def leer_configuracion(self):
        return {fila["clave"]: fila["valor"] for fila in self.conexion.consultar("SELECT clave,valor FROM configuracion")}

    def guardar_configuracion(self, institucion, campus):
        with self.conexion.transaccion():
            for clave, valor in (("institucion", institucion), ("campus", campus)):
                self.conexion.cambiar(
                    "INSERT INTO configuracion VALUES(?,?) ON CONFLICT(clave) DO UPDATE SET valor=excluded.valor",
                    (clave, valor))

    def es_archivo_activo(self, ruta):
        objetivo = Path(ruta).resolve()
        return objetivo in (self.conexion.ruta, *[Path(str(self.conexion.ruta) + sufijo)
                    for sufijo in ("-wal", "-shm", "-journal")])

    def guardar_copia(self, ruta):
        destino = Path(ruta).resolve()
        if self.es_archivo_activo(destino):
            raise ValueError("Elige una ruta distinta de la base activa.")
        temporal = None
        try:
            with tempfile.NamedTemporaryFile(dir=destino.parent, delete=False) as archivo:
                temporal = Path(archivo.name)
            with closing(sqlite3.connect(temporal)) as copia:
                self.conexion.conexion.backup(copia)
            os.replace(temporal, destino)
        except (OSError, sqlite3.Error) as error:
            raise ValueError("No se pudo guardar la copia de seguridad.") from error
        finally:
            if temporal is not None:
                temporal.unlink(missing_ok=True)

    def recuperar_copia(self, ruta):
        origen = Path(ruta).resolve()
        if origen == self.conexion.ruta or not origen.is_file():
            raise ValueError("Selecciona un archivo de respaldo distinto de la base activa.")
        try:
            with closing(sqlite3.connect(origen.as_uri() + "?mode=ro", uri=True)) as copia:
                version = copia.execute("PRAGMA user_version").fetchone()[0]
                if version != 2 or copia.execute("PRAGMA integrity_check").fetchone() != ("ok",):
                    raise ValueError("La copia no corresponde a una base GEHA v2.0 válida.")
                if copia.execute("PRAGMA foreign_key_check").fetchone():
                    raise ValueError("La copia contiene referencias inválidas.")
                if not copia.execute("SELECT 1 FROM usuarios WHERE rol='administrador' AND activo=1").fetchone():
                    raise ValueError("La copia no contiene una cuenta administradora activa.")
                for tabla, campos in CAMPOS.items():
                    copia.execute(f"SELECT {','.join(campos)} FROM {tabla} LIMIT 0")
                copia.execute("SELECT codigo,nombre,cuenta,clave_protegida,rol,activo,puede_aprobar,puede_exportar,facultad "
                             "FROM usuarios LIMIT 0")
                copia.execute("SELECT fecha,usuario,accion,detalle FROM bitacora LIMIT 0")
                copia.execute("SELECT clave,valor FROM configuracion LIMIT 0")
                copia.backup(self.conexion.conexion)
                self.conexion.preparar_bandeja()
        except (OSError, sqlite3.Error) as error:
            raise ValueError("No se pudo restaurar esta copia de GEHA.") from error
