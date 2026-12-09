import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch
import tkinter as tk
from tkinter import ttk
from src.ensamblaje import crear_servicios
from src.interfaz.aplicacion import Aplicacion
from src.interfaz.tema import Tema
from tests.datos_ejemplo import preparar,clase


def pulsar(padre,texto):
    pendientes=[padre]
    while pendientes:
        actual=pendientes.pop()
        for widget in actual.winfo_children():
            if isinstance(widget,ttk.Button) and widget.cget("text")==texto:
                widget.invoke()
                return
            pendientes.append(widget)
    raise AssertionError("Botón no encontrado: "+texto)


class PruebasInterfaz(unittest.TestCase):
    def test_acceso_catalogos_horario_y_tema(self):
        with tempfile.TemporaryDirectory() as carpeta:
            db,acceso,catalogos,horarios,sesion=crear_servicios(Path(carpeta)/"ui.db")
            raiz=None
            try:
                preparar(acceso,catalogos,horarios)
                raiz=tk.Tk()
                tema=Tema(raiz)
                app=Aplicacion(raiz,acceso,catalogos,horarios,sesion,tema)
                raiz.withdraw()
                app.vista.formulario.escribir({"cuenta":"plan","clave":"ClavePrueba456"})
                pulsar(app,"Iniciar sesión")
                self.assertEqual(sesion.usuario.cuenta,"plan")
                pulsar(app,"Oferta académica")
                app.vista.selector.current(1)
                app.vista.al_cambiar()
                app.vista.formulario.escribir({"codigo":"OTRA","nombre":"Otra","nivel":"3","horas_teoria":"1","horas_practica":"1"})
                pulsar(app,"Guardar registro")
                self.assertEqual(len(catalogos.listar("materias")),3)
                app.vista.formulario.escribir({"nombre":"Pendiente"})
                app.boton_tema.invoke()
                self.assertEqual(app.vista.formulario.leer()["nombre"],"Pendiente")
                self.assertEqual(tema.nombre,"oscuro")
                pulsar(app,"Horarios")
                vista=app.vista
                vista.pestanas.select(vista.asignaciones)
                panel=vista.asignaciones
                panel.selector.set("H")
                panel.actualizar()
                panel.formulario.escribir(clase())
                pulsar(panel,"Guardar clase")
                self.assertEqual(len(horarios.listar_clases("H")),1)
                panel.formulario.escribir(clase("C2",bloque="B3"))
                with patch("src.interfaz.vista_base.messagebox.showwarning") as aviso:
                    pulsar(panel,"Guardar clase")
                    aviso.assert_called_once()
                self.assertEqual(len(horarios.listar_clases("H")),1)
                panel.tabla.selection_set("C1")
                panel.cargar()
                with patch("src.interfaz.vista_asignaciones.messagebox.askyesno",return_value=True):
                    pulsar(panel,"Eliminar clase")
                self.assertEqual(horarios.listar_clases("H"),[])
                pulsar(app,"Cerrar sesión")
                self.assertIsNone(sesion.usuario)
            finally:
                if raiz is not None:
                    raiz.destroy()
                db.cerrar()

    def test_sugerencia_tutoria_versiones_pdf_y_administracion(self):
        from demo_geha import preparar_demostracion
        from tests.test_entrega import practica

        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        carpeta = temporal.name
        if carpeta:
            ruta = Path(carpeta)
            db, acceso, catalogos, horarios, sesion = crear_servicios(ruta / "interfaz.db")
            self.addCleanup(db.cerrar)
            preparar_demostracion(acceso, catalogos, horarios)
            raiz = tk.Tk()
            self.addCleanup(raiz.destroy)
            app = Aplicacion(raiz, acceso, catalogos, horarios, sesion, Tema(raiz))
            app.vista.formulario.escribir({"cuenta": "plan", "clave": "PlanGeha2026"})
            pulsar(app, "Iniciar sesión")
            pulsar(app, "Horarios")
            vista = app.vista
            panel = vista.asignaciones
            vista.pestanas.select(panel)
            panel.formulario.escribir(practica(bloque_horario="LU08"))
            with patch("src.interfaz.vista_base.messagebox.showwarning") as aviso:
                pulsar(panel, "Guardar clase")
                self.assertIn("Cruce", aviso.call_args.args[1])
            pulsar(panel, "Sugerir opciones")
            sugerencias = next(widget for widget in panel.winfo_children() if isinstance(widget, tk.Toplevel))
            sugerencias.panel.tabla.selection_set("0")
            pulsar(sugerencias, "Aplicar a formulario")
            self.assertEqual(panel.formulario.leer()["bloque_horario"], "LU09")
            pulsar(panel, "Guardar clase")
            panel.formulario.escribir(practica(codigo="TUT", tipo="tutoria", aula="A101", bloque_horario="MA08",
                                              necesita_laboratorio=0, equipos_necesarios="", personal_apoyo=""))
            pulsar(panel, "Guardar clase")
            self.assertEqual(len(horarios.consultar("SW-3A")), 3)
            vista.pestanas.select(vista.revision)
            pulsar(vista.revision, "Revisar horario")
            self.assertEqual(vista.revision.pendientes.tabla.get_children(), ())
            vista.pestanas.select(vista.lista)
            vista.lista.tabla.selection_set("SW-3A")
            with patch("src.interfaz.vista_lista_horarios.messagebox.askyesno", return_value=True):
                pulsar(vista.lista, "Registrar aprobación")
            vista.pestanas.select(vista.consulta)
            vista.consulta.formulario.escribir({"aula": "LAB1"})
            pulsar(vista.consulta, "Aplicar filtros")
            self.assertEqual(len(vista.consulta.tabla.get_children()), 1)
            self.assertEqual(len(vista.consulta.calendario.filas), 1)
            with patch("src.interfaz.vista_consulta.filedialog.asksaveasfilename", return_value=str(ruta / "geha.pdf")), \
                 patch("src.interfaz.vista_consulta.messagebox.showinfo"):
                pulsar(vista.consulta, "Exportar PDF")
            self.assertTrue((ruta / "geha.pdf").is_file())
            vista.pestanas.select(vista.lista)
            with patch("src.interfaz.vista_lista_horarios.simpledialog.askstring", return_value="SW-R2"):
                pulsar(vista.lista, "Crear revisión")
            self.assertEqual(vista.asignaciones.selector.get(), "SW-R2")
            pulsar(app, "Cerrar sesión")
            app.vista.formulario.escribir({"cuenta": "admin", "clave": "AdminGeha2026"})
            pulsar(app, "Iniciar sesión")
            pulsar(app, "Administración")
            with patch("src.interfaz.vista_administracion.filedialog.asksaveasfilename", return_value=str(ruta / "copia.db")), \
                 patch("src.interfaz.vista_administracion.messagebox.showinfo"):
                pulsar(app.vista, "Guardar copia")
            self.assertTrue((ruta / "copia.db").is_file())
            with patch("src.interfaz.vista_administracion.filedialog.askopenfilename", return_value=str(ruta / "copia.db")), \
                 patch("src.interfaz.vista_administracion.messagebox.askyesno", return_value=True), \
                 patch("src.interfaz.vista_administracion.messagebox.showinfo"):
                pulsar(app.vista, "Restaurar copia")
            self.assertIsNone(sesion.usuario)
