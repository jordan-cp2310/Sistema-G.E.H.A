from tkinter import ttk

from src.interfaz.vista_lista_horarios import ListaHorarios
from src.interfaz.vista_asignaciones import Asignaciones
from src.interfaz.vista_consulta import VistaConsulta
from src.interfaz.vista_revision import VistaRevision


class VistaHorarios(ttk.Frame):
    def __init__(self, padre, horarios, catalogos):
        super().__init__(padre)
        ttk.Label(self, text="Planificación asistida", style="Titulo.TLabel").pack(anchor="w", pady=(0, 10))
        ttk.Label(self, text="Define el alcance, compara opciones y revisa la carga antes de aprobar.",
                  style="Muted.TLabel").pack(anchor="w", pady=(0, 14))
        self.pestanas = ttk.Notebook(self)
        self.pestanas.pack(fill="both", expand=True)
        self.asignaciones = Asignaciones(self.pestanas, horarios, catalogos)
        self.lista = ListaHorarios(self.pestanas, horarios, catalogos, self.actualizar)
        self.revision = VistaRevision(self.pestanas, horarios)
        self.consulta = VistaConsulta(self.pestanas, horarios, catalogos)
        self.pestanas.add(self.lista, text="1  Horarios y versiones")
        self.pestanas.add(self.asignaciones, text="2  Asignaciones")
        self.pestanas.add(self.revision, text="3  Revisar carga")
        self.pestanas.add(self.consulta, text="4  Calendario y PDF")
        self.previa = self.lista
        self.pestanas.bind("<<NotebookTabChanged>>", self.al_cambiar)

    def actualizar(self, codigo=""):
        if codigo:
            self.asignaciones.selector.set(codigo)
        self.asignaciones.actualizar_selector()
        self.revision.actualizar_selector(codigo)
        self.consulta.actualizar_selector(codigo)

    def al_cambiar(self, evento=None):
        seleccion = self.pestanas.select()
        codigo = ""
        if self.previa is self.lista:
            seleccionadas = self.lista.tabla.selection()
            codigo = seleccionadas[0] if seleccionadas else ""
        else:
            codigo = self.previa.selector.get()
        for vista in (self.lista, self.asignaciones, self.revision, self.consulta):
            if seleccion != str(vista):
                continue
            if vista is self.lista:
                vista.actualizar()
                if codigo in vista.tabla.get_children():
                    vista.tabla.selection_set(codigo)
            elif vista is self.asignaciones:
                conservar = not codigo or codigo == vista.selector.get()
                datos = vista.formulario.leer()
                anterior = vista.codigo_anterior
                if codigo:
                    vista.selector.set(codigo)
                vista.ejecutar(vista.actualizar_opciones)
                if conservar:
                    vista.formulario.escribir(datos)
                    vista.codigo_anterior = anterior
            else:
                vista.ejecutar(lambda: vista.actualizar_selector(codigo))
            self.previa = vista
