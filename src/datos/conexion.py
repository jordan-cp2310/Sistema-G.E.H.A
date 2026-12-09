"""Conexión local y límites de transacción compartidos por los repositorios."""
import sqlite3
from contextlib import contextmanager
from pathlib import Path

from src.datos.esquema import SQL, TABLAS_HORARIOS, INDICES


class ConexionSQLite:
    def __init__(self, ruta):
        self.ruta = Path(ruta).resolve()
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        self.conexion = sqlite3.connect(self.ruta)
        self.conexion.row_factory = sqlite3.Row
        try:
            self.conexion.execute("PRAGMA foreign_keys=ON")
            if self.conexion.execute("PRAGMA user_version").fetchone()[0] > 2:
                raise ValueError("Esta base requiere una versión más reciente de GEHA.")
            self.conexion.executescript(SQL + TABLAS_HORARIOS)
            self._migrar()
            self.preparar_bandeja()
        except Exception:
            self.conexion.close()
            raise

    def preparar_bandeja(self):
        self.conexion.execute("""CREATE TABLE IF NOT EXISTS notificaciones(
                id INTEGER PRIMARY KEY, usuario INTEGER NOT NULL REFERENCES usuarios(codigo),
                horario TEXT NOT NULL, estado TEXT NOT NULL, fecha TEXT NOT NULL
            )""")

    def _migrar(self):
        db = self.conexion
        db.execute("PRAGMA foreign_keys=OFF")
        try:
            with self.transaccion():
                for tabla, columna, definicion in (
                    ("usuarios", "puede_aprobar", "INTEGER NOT NULL DEFAULT 1"),
                    ("usuarios", "puede_exportar", "INTEGER NOT NULL DEFAULT 1"),
                    ("usuarios", "facultad", "TEXT REFERENCES facultades(codigo)"),
                    ("paralelos", "extensiones", "TEXT NOT NULL DEFAULT ''"),
                    ("profesores", "bloqueos", "TEXT NOT NULL DEFAULT ''"),
                    ("personal", "bloqueos", "TEXT NOT NULL DEFAULT ''"),
                ):
                    if not self._tiene_columna(tabla, columna):
                        db.execute(f"ALTER TABLE {tabla} ADD COLUMN {columna} {definicion}")
                if not self._tiene_columna("horarios", "raiz"):
                    # SQLite no permite cambiar CHECK. Reconstruimos ambas tablas conservando las referencias.
                    db.execute("ALTER TABLE clases RENAME TO clases_v12")
                    db.execute("ALTER TABLE horarios RENAME TO horarios_v12")
                    for sentencia in TABLAS_HORARIOS.strip().rstrip(";").split(";"):
                        db.execute(sentencia)
                    db.execute("""INSERT INTO horarios(codigo,nombre,periodo,responsable,version,estado,raiz)
                                  SELECT codigo,nombre,periodo,responsable,version,estado,codigo FROM horarios_v12""")
                    db.execute("INSERT INTO clases SELECT *, codigo FROM clases_v12")
                    db.execute("DROP TABLE clases_v12")
                    db.execute("DROP TABLE horarios_v12")
                for sentencia in INDICES.strip().rstrip(";").split(";"):
                    db.execute(sentencia)
                db.execute("PRAGMA user_version=2")
                if db.execute("PRAGMA foreign_key_check").fetchone():
                    raise ValueError("La base local contiene referencias inválidas.")
        finally:
            db.execute("PRAGMA foreign_keys=ON")

    def _tiene_columna(self, tabla, columna):
        return any(fila["name"] == columna for fila in self.conexion.execute(f"PRAGMA table_info({tabla})"))

    @contextmanager
    def transaccion(self):
        if self.conexion.in_transaction:
            yield
            return
        try:
            self.conexion.execute("BEGIN IMMEDIATE")
            yield
            self.conexion.commit()
        except sqlite3.IntegrityError as error:
            self.conexion.rollback()
            raise ValueError("Código/cuenta repetida o registro relacionado. Revisa las referencias.") from error
        except sqlite3.Error as error:
            self.conexion.rollback()
            raise ValueError("No se pudo guardar en la base de datos local.") from error
        except BaseException:
            self.conexion.rollback()
            raise

    def consultar(self, sql, valores=()):
        try:
            return [dict(fila) for fila in self.conexion.execute(sql, valores)]
        except sqlite3.Error as error:
            raise ValueError("No se pudo consultar la base de datos local.") from error

    def cambiar(self, sql, valores):
        with self.transaccion():
            return self.conexion.execute(sql, valores).rowcount

    def cerrar(self):
        self.conexion.close()
