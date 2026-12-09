"""Punto de composición de las dependencias de GEHA."""
from src.datos.administracion import AdministracionSQLite
from src.datos.conexion import ConexionSQLite
from src.datos.esquema import CAMPOS
from src.datos.exportacion_pdf import ExportadorReportLab
from src.datos.usuarios import RepositorioUsuariosSQLite
from src.datos.repositorio_sqlite import RepositorioSQLite
from src.seguridad import SeguridadPBKDF2
from src.servicios.sesion import Sesion
from src.servicios.acceso import ServicioAcceso
from src.servicios.catalogos import ServicioCatalogos
from src.servicios.construccion_modelos import ConstructorModelos
from src.servicios.creacion_usuarios import creadores_por_rol
from src.servicios.horarios import ServicioHorarios
from src.servicios.sugerencias import ConservarBloque, ConservarDocente, PrimerBloqueDisponible, Sugerencias


def crear_servicios(ruta):
    conexion = ConexionSQLite(ruta)
    usuarios = RepositorioUsuariosSQLite(conexion)
    repositorios = {tabla: RepositorioSQLite(conexion, tabla) for tabla in CAMPOS}
    administracion = AdministracionSQLite(conexion)
    sesion = Sesion(usuarios, creadores_por_rol())
    acceso = ServicioAcceso(usuarios, SeguridadPBKDF2(), sesion, administracion, conexion.transaccion)
    constructor = ConstructorModelos(repositorios)
    catalogos = ServicioCatalogos(repositorios, constructor, sesion, conexion.transaccion, administracion)
    sugerencias = Sugerencias({"docente": ConservarDocente(), "bloque": ConservarBloque(),
                              "primero": PrimerBloqueDisponible()})
    horarios = ServicioHorarios(repositorios["horarios"], repositorios["clases"], catalogos, sesion,
                                conexion.transaccion, administracion, sugerencias, ExportadorReportLab())
    return conexion, acceso, catalogos, horarios, sesion
