"""Resumen accionable del alcance académico de la sesión."""
from tkinter import ttk
from src.interfaz.componentes import TarjetaResumen
from src.interfaz.vista_base import VistaBase


class VistaInicio(VistaBase):
    def __init__(self, padre, catalogos, horarios, abrir_horarios, abrir_oferta, abrir_recursos):
        super().__init__(padre)
        ttk.Label(self, text="Cada sesión, en su lugar", style="Titulo.TLabel").pack(anchor="w")
        ttk.Label(self, text="Revisa el avance de tu facultad y decide el siguiente paso.",
                  style="Muted.TLabel").pack(anchor="w", pady=(8, 20))
        filas = horarios.listar()
        borradores = [f for f in filas if f["estado"] == "borrador"]
        diagnosticos = [horarios.diagnostico(f["codigo"]) for f in borradores]
        pendiente = sum(sum(p["pendientes"] for p in d["pendientes"]) for d in diagnosticos)
        tarjetas = ttk.Frame(self)
        tarjetas.pack(fill="x", pady=(0, 20))
        datos = [("Paralelos", len(catalogos.listar("paralelos")), "Oferta de tu alcance"),
                 ("Borradores", len(borradores), "En planificación"),
                 ("Horas pendientes", f"{pendiente / 60:g}", "Teoría y práctica"),
                 ("Aprobados", sum(f["estado"] == "aprobado" for f in filas), "Versiones vigentes")]
        for i, (titulo, valor, detalle) in enumerate(datos):
            tarjeta = TarjetaResumen(tarjetas, titulo, detalle)
            tarjeta.actualizar(valor)
            tarjeta.grid(row=0, column=i, sticky="nsew", padx=(0, 10 if i < 3 else 0))
            tarjetas.columnconfigure(i, weight=1, uniform="kpi")
        siguiente = ttk.Frame(self, style="Card.TFrame", padding=18)
        siguiente.pack(fill="x", pady=(0, 18))
        ttk.Label(siguiente, text="Continúa la planificación", style="Heading.Card.TLabel").pack(anchor="w")
        texto = "Crea un borrador con los paralelos y el periodo que vas a organizar."
        if borradores:
            texto = f"{borradores[0]['nombre']} · Revisa la carga y completa las sesiones pendientes."
        ttk.Label(siguiente, text=texto, style="Muted.Card.TLabel", wraplength=750).pack(anchor="w", pady=8)
        ttk.Button(siguiente, text="Abrir planificación", style="Primary.TButton", command=abrir_horarios).pack(anchor="w")
        cabecera = ttk.Frame(self)
        cabecera.pack(fill="x", pady=(0, 10))
        ttk.Label(cabecera, text="Horarios y versiones", style="Section.TLabel").pack(side="left")
        ttk.Button(cabecera, text="Revisar recursos", command=abrir_recursos).pack(side="right")
        ttk.Button(cabecera, text="Configurar oferta", command=abrir_oferta).pack(side="right", padx=8)
        self.crear_tabla(self, ("codigo", "nombre", "periodo", "version", "estado"))
        self.llenar_tabla(filas)
        self.tabla.bind("<Double-1>", lambda e: abrir_horarios())
        self.estado.configure(text="El sistema valida y propone. El planificador selecciona, confirma y registra la aprobación.")
