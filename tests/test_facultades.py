"""Regresión de aislamiento académico y coordinación de recursos compartidos."""
import tempfile
import unittest
from pathlib import Path
from src.ensamblaje import crear_servicios
from tests.datos_ejemplo import preparar, clase


class PruebasFacultades(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporal = tempfile.TemporaryDirectory()
        cls.db, cls.acceso, cls.catalogos, cls.horarios, cls.sesion = crear_servicios(Path(cls.temporal.name)/"facultades.db")
        preparar(cls.acceso, cls.catalogos, cls.horarios)
        cls.catalogos.guardar("facultades", {"codigo": "OTRA", "nombre": "Otra facultad"})
        cls.catalogos.guardar("carreras", {"codigo": "EXT", "nombre": "Otra carrera", "facultad": "OTRA", "materias": "POO"})
        cls.catalogos.guardar("paralelos", {"codigo": "EXT-A", "nombre": "Otro paralelo", "nivel": 3, "jornada": "mañana",
                               "cantidad_estudiantes": 20, "carrera": "EXT", "periodo": "P", "materias": "POO"})
        cls.horarios.crear("EXTERNO", "Horario de otra facultad", "P", "EXT-A")
        cls.horarios.guardar_clase(clase("EXTERNA", horario="EXTERNO", paralelo="EXT-A", profesor="PRO2"))
        cls.acceso.iniciar_sesion("admin", "ClavePrueba123")
        cls.plan = cls.acceso.listar_planificadores()[0]["codigo"]
        cls.acceso.asignar_facultad(cls.plan, "F")

    @classmethod
    def tearDownClass(cls):
        cls.db.cerrar()
        cls.temporal.cleanup()

    def setUp(self):
        self.sesion.abrir(self.sesion.usuarios.obtener(self.plan))

    def test_solo_carreras_paralelos_y_horarios_de_su_facultad(self):
        self.assertEqual([f["codigo"] for f in self.catalogos.listar("carreras")], ["SOFT"])
        self.assertEqual({f["codigo"] for f in self.catalogos.listar("paralelos")}, {"A", "B"})
        self.assertNotIn("EXTERNO", [f["codigo"] for f in self.horarios.listar()])

    def test_codigo_externo_no_elude_el_servicio(self):
        for operacion in (lambda: self.horarios.consultar("EXTERNO"),
                          lambda: self.horarios.diagnostico("EXTERNO"),
                          lambda: self.horarios.eliminar_horario("EXTERNO"),
                          lambda: self.horarios.eliminar_clase("EXTERNA"),
                          lambda: self.horarios.registrar_aprobacion("EXTERNO"),
                          lambda: self.horarios.exportar_pdf("EXTERNO", "invalido.pdf")):
            with self.assertRaises(PermissionError):
                operacion()

    def test_creacion_resuelve_alcance_vacio_solo_en_su_facultad(self):
        horario = self.horarios.crear("LOCAL", "Alcance explícito", "P")
        self.assertEqual(set(horario.paralelos), {"A", "B"})
        with self.assertRaises(PermissionError):
            self.horarios.crear("INVALIDO", "Inválido", "P", "EXT-A")

    def test_no_edita_catalogos_de_otra_facultad(self):
        with self.assertRaises(PermissionError):
            self.catalogos.eliminar("paralelos", "EXT-A")
        datos = dict(self.catalogos.repositorios["paralelos"].obtener("EXT-A"), cantidad_estudiantes=10)
        with self.assertRaises(PermissionError):
            self.catalogos.guardar("paralelos", datos, "EXT-A")

    def test_cruce_de_espacio_compartido_entre_facultades(self):
        with self.assertRaisesRegex(ValueError, "Cruce de espacio"):
            self.horarios.guardar_clase(clase())
        self.assertEqual(self.horarios.listar_clases("H"), [])

    def test_cruce_de_docente_compartido_entre_facultades(self):
        with self.assertRaisesRegex(ValueError, "Cruce de profesor"):
            self.horarios.guardar_clase(clase(profesor="PRO2", aula="LAB"))

    def test_no_modifica_recurso_usado_por_otra_facultad(self):
        datos = dict(self.catalogos.repositorios["espacios"].obtener("AU"), capacidad=10)
        with self.assertRaisesRegex(PermissionError, "compartido"):
            self.catalogos.guardar("espacios", datos, "AU")

    def test_no_puede_insertar_sesion_con_paralelo_externo(self):
        with self.assertRaises(PermissionError):
            self.horarios.guardar_clase(clase(paralelo="EXT-A", bloque="B2"))
