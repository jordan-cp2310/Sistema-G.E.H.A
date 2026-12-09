from tkinter import ttk, filedialog, messagebox

from src.interfaz.catalogos_config import campos_con_opciones
from src.interfaz.formulario import Formulario
from src.interfaz.vista_base import VistaBase
from src.interfaz.calendario import CalendarioSemanal


class VistaConsulta(VistaBase):
    def __init__(self, padre, horarios, catalogos):
        super().__init__(padre)
        self.horarios = horarios
        barra = ttk.Frame(self)
        barra.pack(fill="x", pady=10)
        ttk.Label(barra, text="Horario").pack(side="left")
        self.selector = ttk.Combobox(barra, state="readonly", width=16)
        self.selector.pack(side="left", padx=8)
        self.selector.bind("<<ComboboxSelected>>", self.al_actualizar)
        ttk.Button(barra, text="Aplicar filtros", command=self.al_actualizar).pack(side="left")
        ttk.Button(barra, text="Limpiar filtros", command=self.limpiar).pack(side="left", padx=8)
        self.boton_filtros = ttk.Button(barra, text="Filtros", command=self.alternar_filtros)
        self.boton_filtros.pack(side="left")
        ttk.Button(barra, text="Exportar PDF", style="Primary.TButton", command=self.al_exportar).pack(side="right")
        campos = (("facultad", "Facultad", "facultades"), ("carrera", "Carrera", "carreras"),
                  ("nivel", "Nivel", None), ("jornada", "Jornada", ("mañana", "tarde", "noche")),
                  ("paralelo", "Paralelo", "paralelos"), ("profesor", "Docente", "profesores"),
                  ("aula", "Espacio", "espacios"))
        opciones = []
        for campo, etiqueta, valores in campos_con_opciones(campos, catalogos):
            valores = {"": "Todos", **valores} if isinstance(valores, dict) else (("", *valores) if valores is not None else None)
            opciones.append((campo, etiqueta, valores))
        self.formulario = Formulario(self, opciones, columnas=4)
        self.filtros_visibles = False
        vistas = self.vistas = ttk.Notebook(self)
        vistas.pack(fill="both", expand=True, pady=(10, 0))
        lista = ttk.Frame(vistas)
        calendario = self.pestana_calendario = ttk.Frame(vistas)
        vistas.add(lista, text="Lista de sesiones")
        vistas.add(calendario, text="Calendario semanal")
        self.crear_tabla(lista, ("dia", "inicio", "fin", "paralelo", "materia", "profesor", "aula", "tipo"))
        self.calendario = CalendarioSemanal(calendario)
        self.calendario.pack(fill="both", expand=True)
        vistas.select(calendario)
        self.actualizar_selector()

    def alternar_filtros(self):
        self.filtros_visibles = not self.filtros_visibles
        if self.filtros_visibles:
            self.formulario.pack(fill="x", before=self.vistas)
        else:
            self.formulario.pack_forget()
        self.boton_filtros.configure(text="Ocultar filtros" if self.filtros_visibles else "Filtros")

    def actualizar_selector(self, codigo=""):
        anterior = codigo or self.selector.get()
        codigos = [fila["codigo"] for fila in self.horarios.listar()]
        self.selector.configure(values=codigos)
        self.selector.set(anterior if anterior in codigos else next(iter(codigos), ""))
        self.actualizar()

    def al_actualizar(self, evento=None):
        self.ejecutar(self.actualizar)

    def limpiar(self):
        self.formulario.limpiar()
        self.al_actualizar()

    def actualizar(self):
        codigo = self.selector.get()
        filas = self.horarios.consultar(codigo, self.formulario.leer()) if codigo else []
        self.llenar_tabla(filas)
        self.calendario.llenar_tabla(filas)
        activos = sum(bool(v) for v in self.formulario.leer().values())
        self.estado.configure(text=f"{len(filas)} sesiones · {activos} filtros activos · Lista, calendario y PDF comparten los filtros.")

    def al_exportar(self):
        self.ejecutar(self.exportar)

    def exportar(self):
        codigo = self.selector.get()
        if not codigo:
            raise ValueError("Selecciona un horario existente.")
        padre = self.winfo_toplevel()
        ruta = filedialog.asksaveasfilename(parent=padre, defaultextension=".pdf",
                                          filetypes=(("PDF", "*.pdf"),), initialfile="Horario_GEHA.pdf")
        if ruta:
            self.horarios.exportar_pdf(codigo, ruta, self.formulario.leer())
            self.actualizar()
            messagebox.showinfo("PDF guardado", "Se exportaron las sesiones de la consulta.", parent=padre)
