from tkinter import ttk, messagebox, simpledialog

from src.interfaz.vista_base import VistaBase
from src.interfaz.formulario import Formulario
from src.interfaz.catalogos_config import campos_con_opciones


class ListaHorarios(VistaBase):
    def __init__(self, padre, horarios, catalogos, al_cambiar):
        super().__init__(padre)
        self.horarios = horarios
        self.al_cambiar = al_cambiar
        campos = (("codigo", "Código", None), ("nombre", "Nombre", None),
                  ("periodo", "Periodo", "periodos"), ("paralelos", "Paralelos (códigos por comas)", None))
        self.formulario = Formulario(self, campos_con_opciones(campos, catalogos))
        self.formulario.pack(fill="x", pady=(10, 4))
        ttk.Label(self, text="Paralelos vacíos: se incluirá la oferta del periodo dentro de tu facultad.",
                  style="Muted.TLabel").pack(anchor="w")
        botones = ttk.Frame(self)
        botones.pack(fill="x", pady=10)
        ttk.Button(botones, text="Crear horario", style="Primary.TButton", command=self.al_crear).pack(side="left")
        ttk.Button(botones, text="Crear revisión", command=self.al_revision).pack(side="left", padx=8)
        ttk.Button(botones, text="Registrar aprobación", command=self.al_aprobar).pack(side="left")
        ttk.Button(botones, text="Eliminar borrador", style="Danger.TButton",
                   command=self.al_eliminar).pack(side="left", padx=8)
        self.crear_tabla(self, ("codigo", "nombre", "periodo", "paralelos", "version", "estado", "origen"))
        self.actualizar()

    def actualizar(self):
        filas = self.horarios.listar()
        self.llenar_tabla(filas)
        self.estado.configure(text=f"{len(filas)} horarios · Revisa la carga antes de registrar la aprobación interna.")

    def al_crear(self):
        self.ejecutar(self.crear)

    def crear(self):
        d = self.formulario.leer()
        nuevo = self.horarios.crear(d["codigo"], d["nombre"], d["periodo"], d["paralelos"])
        self.formulario.limpiar()
        self._recargar(nuevo.codigo)

    def _recargar(self, codigo=""):
        self.actualizar()
        if codigo:
            self.tabla.selection_set(codigo)
        self.al_cambiar(codigo)

    def al_revision(self):
        self.ejecutar(self.revision)

    def revision(self):
        codigo = self.seleccionado()
        nuevo = simpledialog.askstring("Crear revisión", "Código para el borrador nuevo:",
                                       parent=self.winfo_toplevel())
        if nuevo is not None:
            revision = self.horarios.crear_revision(codigo, nuevo)
            self._recargar(revision.codigo)
            self.estado.configure(text=f"Borrador {revision.codigo} creado a partir de {codigo}.")

    def al_aprobar(self):
        self.ejecutar(self.aprobar)

    def aprobar(self):
        codigo = self.seleccionado()
        if messagebox.askyesno("Registrar aprobación", f"¿Registrar {codigo} como la versión aprobada vigente?",
                               parent=self.winfo_toplevel()):
            self.horarios.registrar_aprobacion(codigo)
            self._recargar(codigo)
            self.estado.configure(text=f"{codigo} quedó registrado como versión aprobada vigente.")

    def al_eliminar(self):
        self.ejecutar(self.eliminar)

    def eliminar(self):
        codigo = self.seleccionado()
        if messagebox.askyesno("Eliminar borrador", "También se eliminarán sus sesiones. ¿Continuar?",
                               parent=self.winfo_toplevel()):
            self.horarios.eliminar_horario(codigo)
            self._recargar()
