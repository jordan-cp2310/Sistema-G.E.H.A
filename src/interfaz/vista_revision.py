from tkinter import ttk

from src.interfaz.vista_base import VistaBase


class VistaRevision(VistaBase):
    def __init__(self, padre, horarios):
        super().__init__(padre)
        self.horarios = horarios
        barra = ttk.Frame(self)
        barra.pack(fill="x", pady=10)
        ttk.Label(barra, text="Horario").pack(side="left")
        self.selector = ttk.Combobox(barra, state="readonly", width=22)
        self.selector.pack(side="left", padx=8)
        self.selector.bind("<<ComboboxSelected>>", self.al_actualizar)
        ttk.Button(barra, text="Revisar horario", command=self.al_actualizar).pack(side="left")
        resumen = ttk.Frame(self, style="Card.TFrame", padding=14)
        resumen.pack(fill="x", pady=(0, 14))
        self.indicador = ttk.Label(resumen, style="Heading.Card.TLabel")
        self.indicador.pack(anchor="w")
        self.progreso = ttk.Progressbar(resumen, maximum=100)
        self.progreso.pack(fill="x", pady=(10, 0))
        vistas = self.vistas = ttk.Notebook(self)
        vistas.pack(fill="both", expand=True)
        self.pendientes = self._tabla(vistas, "Carga pendiente", ("paralelo", "materia", "tipo", "previstos", "pendientes"))
        self.conflictos = self._tabla(vistas, "Conflictos", ("sesion", "motivo"))
        self.conflictos.tabla.column("motivo", width=600)
        self.cambios = self._tabla(vistas, "Cambios de versión", ("sesion", "cambio", "detalle"))
        self.cambios.tabla.column("detalle", width=540)
        self.carga = self._tabla(vistas, "Docentes y espacios", ("tipo", "recurso", "minutos"))
        self.actualizar_selector()

    def _tabla(self, vistas, titulo, columnas):
        panel = VistaBase(vistas)
        vistas.add(panel, text=titulo)
        panel.crear_tabla(panel, columnas)
        return panel

    def actualizar_selector(self, codigo=""):
        anterior = codigo or self.selector.get()
        codigos = [fila["codigo"] for fila in self.horarios.listar()]
        self.selector.configure(values=codigos)
        self.selector.set(anterior if anterior in codigos else next(iter(codigos), ""))
        self.actualizar()

    def al_actualizar(self, evento=None):
        self.ejecutar(self.actualizar)

    def actualizar(self):
        codigo = self.selector.get()
        if not codigo:
            self.indicador.configure(text="Sin horario seleccionado")
            self.progreso.configure(value=0)
            for vista in (self.pendientes, self.conflictos, self.cambios, self.carga):
                vista.llenar_tabla([])
                vista.estado.configure(text="")
            self.estado.configure(text="Crea un horario para revisar su carga.")
            return
        datos = self.horarios.diagnostico(codigo)
        porcentaje = 100 * datos["ubicados"] / datos["previstos"] if datos["previstos"] else 0
        self.progreso.configure(value=porcentaje)
        listo = datos["previstos"] and not datos["pendientes"] and not datos["conflictos"] and not datos["sin_oferta"]
        estado = "Listo para revisión y aprobación" if listo else "Completa la carga y resuelve los conflictos"
        self.indicador.configure(text=f"{porcentaje:.0f}% de carga base · {estado}")
        self.pendientes.llenar_tabla([dict(fila, codigo=str(n)) for n, fila in enumerate(datos["pendientes"])])
        self.pendientes.estado.configure(text="Carga de teoría y práctica en minutos semanales por materia y paralelo.")
        self.conflictos.llenar_tabla([{"codigo": str(n), "sesion": sesion, "motivo": motivo}
                                    for n, (sesion, motivo) in enumerate(datos["conflictos"])])
        self.conflictos.estado.configure(text=f"{len(datos['conflictos'])} conflictos detectados en el borrador.")
        self.cambios.llenar_tabla([{"codigo": str(n), "sesion": sesion, "cambio": tipo, "detalle": detalle}
                                 for n, (sesion, tipo, detalle) in enumerate(datos["cambios"])])
        self.cambios.estado.configure(text="Comparación con la versión de origen de la revisión.")
        recursos = []
        for tipo, clave in (("Docente", "profesores"), ("Espacio", "espacios")):
            for recurso, cantidad in sorted(datos[clave].items()):
                recursos.append({"codigo": str(len(recursos)), "tipo": tipo, "recurso": recurso, "minutos": cantidad})
        self.carga.llenar_tabla(recursos)
        self.carga.estado.configure(text="Minutos ocupados en este horario, incluidas las tutorías.")
        texto = f"Carga base ubicada: {datos['ubicados']} de {datos['previstos']} min semanales."
        if datos["sin_oferta"]:
            texto += " Sin oferta: " + ", ".join(datos["sin_oferta"]) + "."
        self.estado.configure(text=texto)
