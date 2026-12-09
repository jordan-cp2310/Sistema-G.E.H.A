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

