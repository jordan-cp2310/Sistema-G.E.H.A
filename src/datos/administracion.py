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



