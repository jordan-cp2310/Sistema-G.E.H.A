from tkinter import Toplevel, ttk

from src.interfaz.vista_base import VistaBase


class VistaSugerencias(Toplevel):
    def __init__(self, padre, horarios, datos, codigo_anterior, aplicar, choque=None):
        super().__init__(padre)
        self.title("Alternativas de asignación")
        self.geometry("960x520")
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
        ttk.Label(self.panel, text="Resolver cruce" if choque else "Alternativas de asignación",
                  style="Titulo.TLabel").pack(anchor="w", pady=(0, 14))
        cuerpo = ttk.Panedwindow(self.panel, orient="horizontal")
        cuerpo.pack(fill="both", expand=True)
        inspector = ttk.Frame(cuerpo, style="Card.TFrame", padding=16)
        opciones = ttk.Frame(cuerpo, padding=(14, 0, 0, 0))
        cuerpo.add(inspector, weight=1)
        cuerpo.add(opciones, weight=3)
        ttk.Label(inspector, text="Choque detectado" if choque else "Asignación propuesta",
                  style="Warning.Card.TLabel" if choque else "Heading.Card.TLabel").pack(anchor="w")
        ttk.Label(inspector, text=datos.get("materia", ""), style="Card.TLabel").pack(anchor="w", pady=8)
        if choque:
            bloque = choque.bloque
            ttk.Label(inspector, text=str(choque), style="Card.TLabel",
                      wraplength=210).pack(anchor="w")
            ttk.Label(inspector, text=f"{bloque.dia} · {bloque.inicio}–{bloque.fin}",
                      style="Muted.Card.TLabel").pack(anchor="w", pady=8)
        for clave, etiqueta in (("profesor", "Docente"), ("aula", "Espacio"),
                                 ("paralelo", "Paralelo")):
            valor = datos.get(clave) or "Por asignar"
            ttk.Label(inspector, text=f"{etiqueta}: {valor}", style="Muted.Card.TLabel",
                      wraplength=210).pack(anchor="w", pady=3)
        ttk.Label(opciones, text="Alternativas disponibles", style="Section.TLabel").pack(anchor="w")
        barra = ttk.Frame(opciones)
        barra.pack(fill="x", pady=(0, 10))
        ttk.Label(barra, text="Prioridad").pack(side="left")
        self.selector = ttk.Combobox(barra, state="readonly", width=24,
                                     values=("Conservar docente", "Conservar bloque", "Primer bloque disponible"))
        self.selector.current(0)
        self.selector.pack(side="left", padx=10)
        ttk.Button(barra, text="Buscar", command=self.buscar).pack(side="left")
        pie = ttk.Frame(self.panel)
        pie.pack(side="bottom", fill="x", pady=(10, 0), before=cuerpo)
        ttk.Button(pie, text="Volver a la asignación", command=self.destroy).pack(side="left")
        self.boton_aplicar = ttk.Button(pie, text="Aplicar a formulario", style="Primary.TButton",
                                       command=self.al_aplicar)
        self.boton_aplicar.pack(side="right")
        self.panel.crear_tabla(opciones, ("dia", "inicio", "fin", "profesor", "aula", "motivo"))
        for campo, ancho in (("dia", 90), ("inicio", 68), ("fin", 68),
                             ("profesor", 82), ("aula", 70), ("motivo", 215)):
            self.panel.tabla.column(campo, width=ancho)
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
        prioridad = ("docente", "bloque", "primero")[self.selector.current()]
        self.opciones = self.horarios.sugerir_opciones(self.datos, self.codigo_anterior, prioridad)
        filas = [dict(fila, codigo=str(i)) for i, fila in enumerate(self.opciones)]
        for fila in filas:
            conservados = [titulo for clave, titulo in (("profesor", "docente"), ("aula", "espacio"), ("bloque_horario", "bloque"))
                           if self.datos.get(clave) and fila.get(clave) == self.datos[clave]]
            fila["motivo"] = "Conserva " + ", ".join(conservados) if conservados else "Nueva combinación válida"
        self.panel.llenar_tabla(filas)
        self.boton_aplicar.configure(state="normal" if filas else "disabled")
        if filas:
            self.panel.tabla.selection_set("0")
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
