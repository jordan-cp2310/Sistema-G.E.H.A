import unittest
from src.datos.contrato import Repositorio
from src.datos.esquema import CAMPOS
from src.servicios.catalogos import ServicioCatalogos
from src.servicios.construccion_modelos import ConstructorModelos
from src.servicios.acceso import ServicioAcceso
from src.servicios.sesion import Sesion


class RepositorioMemoria(Repositorio):
    """Sustituto solo de prueba; demuestra que el servicio no crea SQLite."""
    def __init__(self):
        self.filas = {}

    def listar(self):
        return list(self.filas.values())

    def obtener(self,codigo):
        return self.filas.get(codigo)

    def guardar(self,datos,codigo_anterior=None):
        if codigo_anterior is not None:
            del self.filas[codigo_anterior]
        self.filas[datos["codigo"]] = dict(datos)

    def eliminar(self,codigo):
        del self.filas[codigo]


class UsuariosMemoria:
    def __init__(self):
        self.filas = []

    def hay_usuarios(self):
        return bool(self.filas)

    def crear(self,nombre,cuenta,clave,rol,inicial=False):
        self.filas.append({"codigo":len(self.filas)+1,"nombre":nombre,"cuenta":cuenta,
                           "clave_protegida":clave,"rol":rol,"activo":1})

    def buscar(self,cuenta):
        for fila in self.filas:
            if fila["cuenta"] == cuenta:
                return fila
        return None

    def obtener(self,codigo):
        for fila in self.filas:
            if fila["codigo"] == codigo:
                return fila
        return None

    def listar_planificadores(self):
        resultado=[]
        for fila in self.filas:
            if fila["rol"] == "planificador":
                resultado.append(fila)
        return resultado

    def desactivar(self,codigo):
        self.obtener(codigo)["activo"] = 0


class ClavesDePrueba:
    """No se usa en main ni guarda claves reales. Solo sirve como doble de prueba."""
    def proteger(self,clave):
        return "TEST:" + clave

    def comprobar(self,clave,protegida):
        return protegida == "TEST:" + clave


class PruebasInyeccion(unittest.TestCase):
    def test_servicios_funcionan_con_dependencias_en_memoria(self):
        usuarios=UsuariosMemoria()
        sesion=Sesion(usuarios)
        proteccion=ClavesDePrueba()
        acceso=ServicioAcceso(usuarios,proteccion,sesion)
        acceso.configurar_administrador("Admin","admin","ficticia")
        acceso.iniciar_sesion("admin","ficticia")
        acceso.crear_planificador("Plan","plan","ficticia")
        acceso.iniciar_sesion("plan","ficticia")
        repositorios={}
        for tabla in CAMPOS:
            repositorios[tabla]=RepositorioMemoria()
        constructor=ConstructorModelos(repositorios)
        catalogos=ServicioCatalogos(repositorios,constructor,sesion)
        self.assertIs(acceso.seguridad,proteccion)
        self.assertIs(catalogos.repositorios["materias"],repositorios["materias"])
        catalogos.guardar("materias",{"codigo":"M","nombre":"Materia","nivel":1,"horas_teoria":1,"horas_practica":1})
        self.assertEqual(catalogos.listar("materias")[0]["codigo"],"M")
        usuarios.desactivar(2)
        with self.assertRaises(PermissionError):
            catalogos.listar("materias")

    def test_contrato_abstracto_no_se_instancia(self):
        with self.assertRaises(TypeError):
            Repositorio()
