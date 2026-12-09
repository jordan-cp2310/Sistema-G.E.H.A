from tkinter import Toplevel, ttk

from src.interfaz.vista_base import VistaBase


class VistaSugerencias(Toplevel):
    def __init__(self, padre, horarios, datos, codigo_anterior, aplicar):
        super().__init__(padre)
        self.title("Alternativas de asignación")
        self.geometry("850x480")
        self.minsize(560, 340)
        self.transient(padre.winfo_toplevel())
        self.horarios = horarios
        self.datos = datos
        self.codigo_anterior = codigo_anterior
        self.aplicar = aplicar
        self.opciones = []
        self.panel = VistaBase(self)
        self.panel.configure(padding=14)
        self.panel.pack(fill="both", expand=True)
        ttk.Label(self.panel, text="Tú decides la asignación", style="Titulo.TLabel").pack(anchor="w", pady=(0, 8))
        ttk.Label(self.panel, text="Alternativas que cumplen las reglas. Aplicar rellena el formulario; Guardar confirma la sesión.",
                  style="Muted.TLabel", wraplength=780).pack(anchor="w", pady=(0, 16))
        barra = ttk.Frame(self.panel)
        barra.pack(fill="x", pady=(0, 10))
        ttk.Label(barra, text="Prioridad").pack(side="left")
        self.selector = ttk.Combobox(barra, state="readonly", width=24,
                                     values=("Conservar docente", "Conservar bloque"))
        self.selector.current(0)
        self.selector.pack(side="left", padx=10)
        ttk.Button(barra, text="Buscar", command=self.buscar).pack(side="left")
        ttk.Button(barra, text="Aplicar a formulario", style="Primary.TButton",
                   command=self.al_aplicar).pack(side="right")
        self.panel.crear_tabla(self.panel, ("dia", "inicio", "fin", "profesor", "aula", "motivo"))
        self.panel.tabla.column("motivo", width=260)
        self.selector.bind("<<ComboboxSelected>>", self.buscar)
        try:
            self.actualizar()
        except (PermissionError, ValueError):
            self.destroy()
            raise
        self.grab_set()

    def buscar(self, evento=None):
        self.panel.ejecutar(self.actualizar)

    def actualizar(self):
        prioridad = ("docente", "bloque")[self.selector.current()]
        self.opciones = self.horarios.sugerir_opciones(self.datos, self.codigo_anterior, prioridad)
        filas = [dict(fila, codigo=str(i)) for i, fila in enumerate(self.opciones)]
        for fila in filas:
            conservados = [titulo for clave, titulo in (("profesor", "docente"), ("aula", "espacio"), ("bloque_horario", "bloque"))
                           if self.datos.get(clave) and fila.get(clave) == self.datos[clave]]
            fila["motivo"] = "Conserva " + ", ".join(conservados) if conservados else "Nueva combinación válida"
        self.panel.llenar_tabla(filas)
        mensaje = "Selecciona una alternativa. Guarda la sesión para confirmar el cambio."
        if not filas:
            mensaje = "No hay alternativas válidas entre los bloques y recursos registrados."
        self.panel.estado.configure(text=mensaje)

    def al_aplicar(self):
        self.panel.ejecutar(self.aplicar_seleccion)

    def aplicar_seleccion(self):
        opcion = self.opciones[int(self.panel.seleccionado())]
        self.aplicar(dict(self.datos, **opcion))
        self.destroy()
