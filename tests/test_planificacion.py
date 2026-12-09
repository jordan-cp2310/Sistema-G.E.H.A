import unittest
import tempfile
from pathlib import Path
from src.ensamblaje import crear_servicios
from src.modelos.bloque_horario import BloqueHorario
from src.modelos.laboratorio import Laboratorio
from src.modelos.aula import Aula
from tests.datos_ejemplo import preparar,clase


class PruebasPlanificacion(unittest.TestCase):
    def setUp(self):
        self.carpeta = tempfile.TemporaryDirectory()
        self.ruta = Path(self.carpeta.name)/"prueba.db"
        self.db,self.acceso,self.catalogos,self.horarios,self.sesion = crear_servicios(self.ruta)
        preparar(self.acceso,self.catalogos,self.horarios)

    def tearDown(self):
        self.db.cerrar()
        self.carpeta.cleanup()

    def test_persistencia_edicion_y_composicion(self):
        self.horarios.guardar_clase(clase())
        self.horarios.guardar_clase(clase(bloque="B2"),"C1")
        self.assertEqual(self.horarios.listar_clases("H")[0]["bloque_horario"],"B2")
        horario,minutos = self.horarios.resumen("H")
        self.assertEqual(minutos,60)
        self.assertIs(horario.clases[0].horario,horario)
        self.db.cerrar()
        self.db,self.acceso,self.catalogos,self.horarios,self.sesion = crear_servicios(self.ruta)
        self.acceso.iniciar_sesion("plan","ClavePrueba456")
        self.assertEqual(len(self.horarios.listar_clases("H")),1)
        self.horarios.eliminar_horario("H")
        self.assertEqual(self.catalogos.repositorios["clases"].listar(),[])

    def test_cruce_profesor_entre_dos_horarios(self):
        self.horarios.guardar_clase(clase())
        with self.assertRaisesRegex(ValueError,"profesor"):
            self.horarios.guardar_clase(clase("C2","H2",paralelo="B",aula="LAB",bloque="B3"))
        self.assertEqual(len(self.catalogos.repositorios["clases"].listar()),1)

    def test_cruce_aula(self):
        self.horarios.guardar_clase(clase())
        with self.assertRaisesRegex(ValueError,"espacio"):
            self.horarios.guardar_clase(clase("C2",paralelo="B",profesor="PRO2",bloque="B3"))

    def test_cruce_paralelo(self):
        self.horarios.guardar_clase(clase())
        with self.assertRaisesRegex(ValueError,"paralelo"):
            self.horarios.guardar_clase(clase("C2",profesor="PRO2",aula="LAB",bloque="B3"))

    def test_cruce_personal_apoyo(self):
        self.horarios.guardar_clase(clase(apoyo="AP"))
        with self.assertRaisesRegex(ValueError,"personal"):
            self.horarios.guardar_clase(clase("C2",paralelo="B",profesor="PRO2",aula="LAB",bloque="B3",apoyo="AP"))

    def test_bloques_contiguos_no_se_cruzan(self):
        self.horarios.guardar_clase(clase())
        self.horarios.guardar_clase(clase("C2",bloque="B2"))
        self.assertEqual(len(self.horarios.listar_clases("H")),2)
        primero=BloqueHorario("1","Lunes","08:00","09:00")
        segundo=BloqueHorario("2","Martes","08:00","09:00")
        self.assertFalse(primero.se_cruza_con(segundo))











