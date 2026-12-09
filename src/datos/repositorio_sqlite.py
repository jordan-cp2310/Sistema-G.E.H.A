from src.datos.contrato import Repositorio
from src.datos.esquema import CAMPOS


class RepositorioSQLite(Repositorio):
    def __init__(self, conexion, tabla):
        if tabla not in CAMPOS:
            raise ValueError("Tabla no permitida.")
        self.conexion = conexion
        self.tabla = tabla
        self.campos = CAMPOS[tabla]

    def listar(self):
        return self.conexion.consultar("SELECT * FROM " + self.tabla + " ORDER BY codigo")

    def obtener(self, codigo):
        filas = self.conexion.consultar("SELECT * FROM " + self.tabla + " WHERE codigo=?", (codigo,))
        if not filas:
            return None
        return filas[0]

    def guardar(self, datos, codigo_anterior=None):
        valores = []
        for campo in self.campos:
            valores.append(datos[campo])
        if codigo_anterior is None:
            columnas = ",".join(self.campos)
            marcas = ",".join(["?"] * len(self.campos))
            self.conexion.cambiar("INSERT INTO " + self.tabla + " (" + columnas + ") VALUES (" + marcas + ")", valores)
        else:
            cambios = []
            for campo in self.campos:
                cambios.append(campo + "=?")
            valores.append(codigo_anterior)
            cantidad = self.conexion.cambiar("UPDATE " + self.tabla + " SET " + ",".join(cambios) + " WHERE codigo=?", valores)
            if cantidad == 0:
                raise ValueError("El registro ya no existe. Actualiza la lista.")

    def eliminar(self, codigo):
        cantidad = self.conexion.cambiar("DELETE FROM " + self.tabla + " WHERE codigo=?", (codigo,))
        if cantidad == 0:
            raise ValueError("El registro ya no existe.")
