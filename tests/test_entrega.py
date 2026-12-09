import sqlite3
import tempfile
import unittest
from pathlib import Path

from demo_geha import preparar_demostracion
from src.datos.esquema import SQL, TABLAS_HORARIOS
from src.ensamblaje import crear_servicios
from src.modelos.usuario import Administrador, PlanificadorAcademico
from src.servicios.materia_builder import MateriaBuilder


def practica(**cambios):
    datos = {"codigo": "POO-P", "horario": "SW-3A", "materia": "POO", "paralelo": "3A",
             "tipo": "practica", "profesor": "DOC1", "aula": "LAB1", "bloque_horario": "MA08",
             "necesita_laboratorio": 1, "equipos_necesarios": "PC", "personal_apoyo": "TEC1"}
    datos.update(cambios)
    return datos


class PruebasEntrega(unittest.TestCase):
    def setUp(self):
        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        self.carpeta = Path(carpeta.name)
        self.ruta = self.carpeta / "geha.db"
        self.db, self.acceso, self.catalogos, self.horarios, self.sesion = crear_servicios(self.ruta)
        self.addCleanup(self.db.cerrar)
        preparar_demostracion(self.acceso, self.catalogos, self.horarios)
        self.acceso.iniciar_sesion("plan", "PlanGeha2026")

    def _aprobar(self):
        self.horarios.guardar_clase(practica())
        return self.horarios.registrar_aprobacion("SW-3A")

    def test_carga_tutoria_aprobacion_y_consulta(self):
        carga = self.horarios.diagnostico("SW-3A")
        self.assertEqual((carga["ubicados"], carga["previstos"]), (60, 120))
        self.assertEqual(carga["pendientes"][0]["tipo"], "practica")
        tutoria = practica(codigo="TUT", aula="A101", bloque_horario="LU09", necesita_laboratorio=0,
                            equipos_necesarios="", personal_apoyo="")
        with self.assertRaisesRegex(ValueError, "horario base"):
            self.horarios.agregar_tutoria(tutoria)
        with self.assertRaisesRegex(ValueError, "pendientes"):
            self.horarios.registrar_aprobacion("SW-3A")
        self.horarios.guardar_clase(practica())
        with self.assertRaisesRegex(ValueError, "Cruce"):
            self.horarios.agregar_tutoria(dict(tutoria, bloque_horario="LU08"))
        self.horarios.agregar_tutoria(tutoria)
        self.assertEqual(self.horarios.diagnostico("SW-3A")["profesores"]["DOC1"], 180)
        horario = self.horarios.registrar_aprobacion("SW-3A")
        self.assertEqual(horario.estado, "aprobado")
        filtros = {"facultad": "fct", "carrera": "sw", "nivel": 3, "jornada": "mañana",
                   "paralelo": "3A", "profesor": "doc1", "aula": "lab1"}
        filas = self.horarios.consultar(horario.codigo, filtros)
        self.assertEqual([fila["codigo"] for fila in filas], ["POO-P"])
        salida = self.carpeta / "horario.pdf"
        self.horarios.exportar_pdf(horario.codigo, salida, filtros)
        self.assertTrue(salida.read_bytes().startswith(b"%PDF-"))
        with self.assertRaisesRegex(ValueError, "protegida"):
            self.horarios.eliminar_clase("TUT")
        with self.assertRaisesRegex(ValueError, "protegida"):
            self.horarios.eliminar_horario(horario.codigo)

    def test_revision_compara_y_archiva_sin_mutar_el_original(self):
        inicial = self._aprobar()
        revision = self.horarios.crear_revision(inicial.codigo, "SW-R2")
        self.assertEqual(revision.version, 2)
        with self.assertRaisesRegex(ValueError, "Ya existe"):
            self.horarios.crear_revision(inicial.codigo, "OTRA")
        sesiones = {fila["referencia"]: fila for fila in self.horarios.consultar(revision.codigo)}
        anterior = sesiones["POO-P"]["codigo"]
        propuesta = dict(sesiones["POO-P"], bloque_horario="MI08")
        self.horarios.guardar_clase(propuesta, anterior)
        cambios = self.horarios.diagnostico(revision.codigo)["cambios"]
        self.assertEqual(cambios[0][:2], ("POO-P", "Modificada"))
        self.assertIn("MA08", cambios[0][2])
        self.horarios.registrar_aprobacion(revision.codigo)
        estados = {fila["codigo"]: fila["estado"] for fila in self.horarios.listar()}
        self.assertEqual(estados, {"SW-3A": "histórico", "SW-R2": "aprobado"})
        esperado = [("SW-R2", "aprobado"), ("SW-3A", "histórico"), ("SW-3A", "aprobado")]
        for cuenta, clave in (("plan", "PlanGeha2026"), ("admin", "AdminGeha2026")):
            self.acceso.iniciar_sesion(cuenta, clave)
            avisos = [(fila["horario"], fila["estado"]) for fila in self.horarios.listar_notificaciones()]
            self.assertEqual(avisos, esperado)
        self.acceso.iniciar_sesion("plan", "PlanGeha2026")
        self.assertEqual(self.horarios.consultar("SW-3A", {"aula": "LAB1"})[0]["bloque_horario"], "MA08")
        self.assertEqual(self.horarios.consultar("SW-R2", {"aula": "LAB1"})[0]["bloque_horario"], "MI08")

    def test_sugerencias_validas_y_ajustes_operativos(self):
        propuesta = practica(bloque_horario="LU08")
        with self.assertRaisesRegex(ValueError, "Cruce"):
            self.horarios.guardar_clase(propuesta)
        opciones = self.horarios.sugerir_opciones(propuesta, prioridad="bloque")
        self.assertEqual([fila["bloque_horario"] for fila in opciones], ["LU09", "MA08", "MI08"])
        self.assertEqual(len(self.horarios.consultar("SW-3A")), 1)
        self.horarios.guardar_clase(dict(propuesta, **opciones[0]))
        profesor = self.catalogos.listar("profesores")[0]
        profesor["bloqueos"] = "Lunes 09:00-10:00"
        self.catalogos.guardar("profesores", profesor, "DOC1")
        self.assertIn("disponible", self.horarios.diagnostico("SW-3A")["conflictos"][0][1])
        with self.assertRaisesRegex(ValueError, "conflictos"):
            self.horarios.registrar_aprobacion("SW-3A")
        self.horarios.guardar_clase(practica(), "POO-P")
        self.assertEqual(self.horarios.diagnostico("SW-3A")["conflictos"], [])

    def test_strategy_cambia_la_prioridad_sin_cambiar_reglas(self):
        profesor = self.catalogos.listar("profesores")[0]
        profesor["bloqueos"] = "Martes 08:00-09:00"
        self.catalogos.guardar("profesores", profesor, "DOC1")
        self.catalogos.guardar("profesores", dict(profesor, codigo="DOC2", nombre="Docente alternativo", bloqueos=""))
        prioridad_docente = self.horarios.sugerir_opciones(practica(), prioridad="docente")[0]
        prioridad_bloque = self.horarios.sugerir_opciones(practica(), prioridad="bloque")[0]
        self.assertEqual((prioridad_docente["profesor"], prioridad_docente["bloque_horario"]), ("DOC1", "LU09"))
        self.assertEqual((prioridad_bloque["profesor"], prioridad_bloque["bloque_horario"]), ("DOC2", "MA08"))

    def test_extension_autorizada_y_bloqueo_apoyo(self):
        periodo = self.catalogos.listar("periodos")[0]
        periodo["jornadas"] += "; Miércoles 12:00-14:00"
        self.catalogos.guardar("periodos", periodo, "2026-2")
        self.catalogos.guardar("bloques", {"codigo": "MI12", "dia": "Miércoles", "inicio": "12:00", "fin": "13:00"})
        for tipo in ("profesores", "personal"):
            fila = self.catalogos.listar(tipo)[0]
            fila["disponibilidad"] = fila["disponibilidad"].replace("Miércoles 08:00-12:00", "Miércoles 08:00-14:00")
            self.catalogos.guardar(tipo, fila, fila["codigo"])
        datos = practica(bloque_horario="MI12")
        with self.assertRaisesRegex(ValueError, "jornada"):
            self.horarios.guardar_clase(datos)
        paralelo = self.catalogos.listar("paralelos")[0]
        paralelo["extensiones"] = "Miércoles 12:00-14:00"
        self.catalogos.guardar("paralelos", paralelo, "3A")
        apoyo = self.catalogos.listar("personal")[0]
        apoyo["bloqueos"] = "Miércoles 12:15-12:45"
        self.catalogos.guardar("personal", apoyo, "TEC1")
        with self.assertRaisesRegex(ValueError, "apoyo"):
            self.horarios.guardar_clase(datos)
        self.horarios.guardar_clase(dict(datos, personal_apoyo=""))

    def test_permisos_copia_restauracion_y_bitacora(self):
        self.assertIsInstance(self.sesion.usuario, PlanificadorAcademico)
        self.assertEqual(self.sesion.usuario.facultad, "FCT")
        with self.assertRaises(PermissionError):
            self.acceso.guardar_copia(self.carpeta / "no.db")
        self._aprobar()
        admin = self.acceso.iniciar_sesion("admin", "AdminGeha2026")
        self.assertIsInstance(admin, Administrador)
        with self.assertRaises(PermissionError):
            self.horarios.registrar_aprobacion("SW-3A")
        cuenta = self.acceso.listar_planificadores()[0]["codigo"]
        self.acceso.cambiar_permisos(cuenta, False, False)
        self.acceso.iniciar_sesion("plan", "PlanGeha2026")
        with self.assertRaises(PermissionError):
            self.horarios.exportar_pdf("SW-3A", self.carpeta / "no.pdf")
        with self.assertRaises(PermissionError):
            self.horarios.registrar_aprobacion("SW-3A")
        self.acceso.iniciar_sesion("admin", "AdminGeha2026")
        copia = self.carpeta / "respaldo.db"
        self.acceso.guardar_copia(copia)
        with self.assertRaisesRegex(ValueError, "distinta"):
            self.acceso.guardar_copia(self.ruta)
        malo = self.carpeta / "invalido.db"
        malo.write_text("Esto no es GEHA")
        with self.assertRaises(ValueError):
            self.acceso.recuperar_copia(malo)
        self.acceso.cambiar_configuracion("Edición posterior", "Otro campus")
        self.acceso.restablecer_clave(cuenta, "ClaveTemporal123")
        self.acceso.recuperar_copia(copia)
        self.assertIsNone(self.sesion.usuario)
        self.acceso.iniciar_sesion("plan", "PlanGeha2026")
        self.acceso.cambiar_clave("PlanGeha2026", "ClavePropia444")
        self.acceso.iniciar_sesion("plan", "ClavePropia444")
        self.acceso.iniciar_sesion("admin", "AdminGeha2026")
        self.assertIn("Eloy Alfaro", self.acceso.configuracion()["institucion"])
        eventos = {fila["accion"] for fila in self.acceso.bitacora()}
        self.assertTrue({"Recuperar respaldo", "Registrar aprobación interna", "Cambiar contraseña"} <= eventos)

    def test_builder_prototype_y_demanda(self):
        copia = self.catalogos.duplicar_materia("POO", "POO-COPIA")
        self.assertEqual((copia.nivel, copia.horas_semanales), (3, 2))
        otra = self.catalogos.duplicar_materia("POO", "POO-DS", "Diseño")
        self.assertEqual(otra.nombre, "Diseño")
        self.assertEqual(self.catalogos.obtener_objeto("materias", "POO").nombre,
                         "Programación Orientada a Objetos")
        with self.assertRaises(ValueError):
            self.catalogos.duplicar_materia("POO", "POO")
        with self.assertRaises(ValueError):
            MateriaBuilder().con_identidad("P", "Parcial").construir()
        self.assertEqual(self.catalogos.estimar_paralelos(91, 30), 4)


class PruebaMigracion(unittest.TestCase):
    def test_v12_conserva_codigo_sesion_estado_y_referencias(self):
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = Path(carpeta) / "anterior.db"
            conexion = sqlite3.connect(ruta)
            anterior = SQL.replace(",\n puede_aprobar INTEGER NOT NULL DEFAULT 1, puede_exportar INTEGER NOT NULL DEFAULT 1,\n facultad TEXT REFERENCES facultades(codigo)", "")
            anterior = anterior.replace(", extensiones TEXT NOT NULL DEFAULT ''", "")
            anterior = anterior.replace(", bloqueos TEXT NOT NULL DEFAULT ''", "")
            tablas = TABLAS_HORARIOS.replace("CHECK(estado IN ('borrador','aprobado','histórico')),\n"
                " raiz TEXT NOT NULL, origen TEXT NOT NULL DEFAULT '', paralelos TEXT NOT NULL DEFAULT '',\n"
                " aprobado_por INTEGER REFERENCES usuarios(codigo), fecha_aprobacion TEXT NOT NULL DEFAULT '',\n"
                " UNIQUE(raiz,version)", "CHECK(estado='borrador')")
            tablas = tablas.replace("'teoria','practica','tutoria'", "'teoria','practica'").replace(", referencia TEXT NOT NULL", "")
            conexion.executescript(anterior + tablas + """
                INSERT INTO usuarios VALUES(1,'Usuario','usuario','dummy','planificador',1);
                INSERT INTO facultades VALUES('F','Facultad');
                INSERT INTO materias VALUES('M','Materia',1,1,0);
                INSERT INTO carreras VALUES('C','Carrera','F','M');
                INSERT INTO periodos VALUES('P','Periodo','2026-01-01','2026-07-01','Lunes','Lunes 08:00-12:00','');
                INSERT INTO paralelos VALUES('A','Paralelo',1,'mañana',10,'C','P','M');
                INSERT INTO profesores VALUES('D','Docente','M','Lunes 08:00-12:00',4);
                INSERT INTO espacios VALUES('E','Aula','aula',15,'Campus','','','',0);
                INSERT INTO bloques VALUES('B','Lunes','08:00','09:00');
                INSERT INTO horarios VALUES('H','Horario','P',1,1,'borrador');
                INSERT INTO clases VALUES('S','H','M','A','teoria',0,'','D','E','B','');
            """)
            conexion.close()
            db, acceso, catalogos, horarios, sesion = crear_servicios(ruta)
            try:
                sesion.abrir(acceso.usuarios.obtener(1))
                self.assertEqual(horarios.listar()[0]["raiz"], "H")
                self.assertEqual(horarios.consultar("H")[0]["referencia"], "S")
                self.assertEqual(db.consultar("PRAGMA foreign_key_check"), [])
                self.assertEqual(horarios.registrar_aprobacion("H").estado, "aprobado")
            finally:
                db.cerrar()
