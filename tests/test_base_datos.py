
import unittest
import tempfile
import sys
from pathlib import Path
import sqlite3

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.datos.base_datos import BaseDatos


class TestBaseDatos(unittest.TestCase):

    def setUp(self):
        # Crear una base temporal para cada prueba
        self.carpeta = tempfile.TemporaryDirectory()
        ruta = Path(self.carpeta.name) / "prueba.db"
        self.db = BaseDatos(str(ruta))

    def tearDown(self):
        # Cerrar la conexión y eliminar la base temporal
        self.db.cerrar()
        self.carpeta.cleanup()

    def test_conexion_base_datos(self):
        resultado = self.db.conexion.execute(
            "SELECT 1"
        ).fetchone()

        self.assertEqual(resultado[0], 1)

    def test_creacion_tabla_usuarios(self):
        resultado = self.db.conexion.execute("""
            SELECT name FROM sqlite_master
            WHERE type = 'table' AND name = 'usuarios'
        """).fetchone()

        self.assertIsNotNone(resultado)

    def test_creacion_tabla_materias(self):
        resultado = self.db.conexion.execute("""
            SELECT name FROM sqlite_master
            WHERE type = 'table' AND name = 'materias'
        """).fetchone()

        self.assertIsNotNone(resultado)

    def test_inicialmente_no_hay_usuarios(self):
        self.assertFalse(self.db.hay_usuarios())

    def test_crear_y_buscar_usuario(self):
        self.db.crear_usuario(
            nombre="Administrador de prueba",
            cuenta="admin_prueba",
            clave="clave_protegida_de_prueba",
            rol="administrador",
            inicial=True
        )

        usuario = self.db.buscar_cuenta("admin_prueba")

        self.assertIsNotNone(usuario)
        self.assertEqual(
            usuario["nombre"],
            "Administrador de prueba"
        )
        self.assertEqual(
            usuario["rol"],
            "administrador"
        )

    def test_no_permite_cuentas_duplicadas(self):
        self.db.crear_usuario(
            "Administrador",
            "admin",
            "clave",
            "administrador",
            inicial=True
        )

        with self.assertRaises(sqlite3.IntegrityError):
            self.db.crear_usuario(
                "Otro administrador",
                "ADMIN",
                "otra_clave",
                "administrador"
            )

    def test_rechaza_rol_invalido(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.crear_usuario(
                "Usuario de prueba",
                "usuario",
                "clave",
                "profesor"
            )

    def test_claves_foraneas_activadas(self):
        resultado = self.db.conexion.execute(
            "PRAGMA foreign_keys"
        ).fetchone()

        self.assertEqual(resultado[0], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)