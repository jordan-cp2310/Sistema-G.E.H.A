from tkinter import ttk, messagebox
from src.interfaz.vista_base import VistaBase
from src.interfaz.formulario import Formulario
from src.interfaz.desplazable import FormularioDesplazable
from src.modelos.validacion_asignacion import CruceHorario
from src.interfaz.vista_sugerencias import VistaSugerencias
from src.interfaz.catalogos_config import CAMPOS_CLASE, campos_con_opciones


class Asignaciones(VistaBase):
    def __init__(self,padre,horarios,catalogos):
        super().__init__(padre)
        self.horarios = horarios
        self.catalogos = catalogos
        self.codigo_anterior = None
        self.filas = []
        barra = ttk.Frame(self)
        barra.pack(fill="x",pady=10)
        ttk.Label(barra,text="Horario").pack(side="left")
        self.selector = ttk.Combobox(barra,state="readonly",width=25)
        self.selector.pack(side="left",padx=10)
        self.selector.bind("<<ComboboxSelected>>",self.al_seleccionar)
        ttk.Button(barra,text="Actualizar opciones",command=self.al_actualizar).pack(side="left")
        cuerpo = ttk.PanedWindow(self, orient="horizontal")
        cuerpo.pack(fill="both", expand=True)
        editor = ttk.Frame(cuerpo, width=370)
        sesiones = ttk.Frame(cuerpo, padding=(14, 0, 0, 0))
        cuerpo.add(editor, weight=0)
        cuerpo.add(sesiones, weight=1)
        ttk.Label(editor, text="01  Define la sesión", style="Section.TLabel").pack(anchor="w", pady=(0, 8))
        ttk.Label(sesiones, text="Sesiones del horario", style="Section.TLabel").pack(anchor="w", pady=(0, 8))
        ttk.Label(sesiones, text="Selecciona una fila para editarla. Las versiones aprobadas están protegidas.",
                  style="Muted.TLabel", wraplength=450).pack(anchor="w", pady=(0, 10))
        self.editor_scroll = FormularioDesplazable(editor)
        self.editor_scroll.pack(fill="both", expand=True)
        self.formulario = Formulario(self.editor_scroll.contenido, campos_con_opciones(CAMPOS_CLASE, catalogos), columnas=2)
        self.formulario.pack(fill="x")
        self.formulario.entradas["paralelo"].bind("<<ComboboxSelected>>", self.al_dependencias)
        self.formulario.entradas["materia"].bind("<<ComboboxSelected>>", self.al_dependencias)
        botones = ttk.Frame(editor)
        botones.pack(side="bottom", fill="x",pady=10, before=self.editor_scroll)
        ttk.Button(botones,text="Nueva sesión",command=self.limpiar).grid(row=1, column=0, sticky="ew", pady=4)
        self.boton_guardar = ttk.Button(botones, text="Guardar clase", style="Primary.TButton", command=self.al_guardar)
        self.boton_guardar.grid(row=0, column=1, sticky="ew", padx=(8, 0), pady=4)
        self.boton_eliminar = ttk.Button(botones, text="Eliminar clase", style="Danger.TButton", command=self.al_eliminar)
        self.boton_eliminar.grid(row=1, column=1, sticky="ew", padx=(8, 0), pady=4)
        self.boton_sugerir = ttk.Button(botones, text="Sugerir opciones", command=self.al_sugerir)
        self.boton_sugerir.grid(row=0, column=0, sticky="ew", pady=4)
        botones.columnconfigure((0, 1), weight=1)
        self.crear_tabla(sesiones,("codigo","dia","inicio","fin","materia","paralelo","profesor","aula","tipo","personal_apoyo"))
        self.tabla.bind("<<TreeviewSelect>>",self.cargar)
        self.actualizar_selector()

    def actualizar_selector(self):
        anterior = self.selector.get()
        codigos = []
        for fila in self.horarios.listar():
            codigos.append(fila["codigo"])
        self.selector.configure(values=codigos)
        if anterior in codigos:
            self.selector.set(anterior)
        elif codigos:
            self.selector.current(0)
        else:
            self.selector.set("")
        self.actualizar()

    def al_actualizar(self):
        self.ejecutar(self.actualizar_opciones)

    def actualizar_opciones(self):
        for nombre, etiqueta, opciones in campos_con_opciones(CAMPOS_CLASE,self.catalogos):
            entrada = self.formulario.entradas[nombre]
            if isinstance(entrada,ttk.Combobox):
                entrada.configure(values=opciones)
        self.actualizar_selector()

    def al_seleccionar(self,evento=None):
        self.ejecutar(self.actualizar)

    def actualizar(self):
        codigo = self.selector.get()
        self.filas = []
        editable = False
        if codigo:
            self.filas = self.horarios.listar_clases(codigo)
            alcance, _ = self.horarios.resumen(codigo)
            grupos = {f["codigo"]: f for f in self.catalogos.listar("paralelos")
                      if f["periodo"] == alcance.periodo.codigo and (not alcance.paralelos or f["codigo"] in alcance.paralelos)}
            entrada = self.formulario.entradas["paralelo"]
            entrada.configure(values={c: f"{c} · {f['nombre']}" for c, f in grupos.items()})
            horario, minutos = self.horarios.resumen(codigo)
            editable = horario.estado == "borrador"
            self.estado.configure(text=str(len(self.filas))+" sesiones · "+str(minutos)+" minutos semanales · Estado: "+horario.estado)
        else:
            self.estado.configure(text="Primero crea un horario en la pestaña Horarios.")
        for boton in (self.boton_guardar, self.boton_eliminar, self.boton_sugerir):
            boton.configure(state="normal" if editable else "disabled")
        self.llenar_tabla(self.filas)
        self.limpiar()

    def limpiar(self):
        self.codigo_anterior = None
        self.formulario.escribir({"necesita_laboratorio": "0", "tipo": "teoria"})
        self.dependencias()
        for codigo in self.tabla.selection():
            self.tabla.selection_remove(codigo)

    def al_dependencias(self, evento=None):
        self.ejecutar(self.dependencias)

    def dependencias(self):
        """Acota opciones visibles; los servicios vuelven a validar al guardar."""
        datos = self.formulario.leer()
        permitidos = None
        if datos["paralelo"]:
            grupo = self.catalogos.obtener_objeto("paralelos", datos["paralelo"])
            permitidos = grupo.materias
        materias = {f["codigo"]: f"{f['codigo']} · {f['nombre']}" for f in self.catalogos.listar("materias")
                    if permitidos is None or f["codigo"] in permitidos}
        entrada = self.formulario.entradas["materia"]
        entrada.configure(values=materias)
        entrada.set(datos["materia"] if datos["materia"] in materias else "")
        materia = entrada.get()
        profesores = {f["codigo"]: f"{f['codigo']} · {f['nombre']}" for f in self.catalogos.listar("profesores")
                      if not materia or materia in f["materias"].split(",")}
        entrada = self.formulario.entradas["profesor"]
        entrada.configure(values=profesores)
        entrada.set(datos["profesor"] if datos["profesor"] in profesores else "")

    def cargar(self,evento=None):
        if not self.tabla.selection():
            return
        self.codigo_anterior = self.seleccionado()
        for fila in self.filas:
            if fila["codigo"] == self.codigo_anterior:
                self.formulario.escribir(fila)
                return

    def al_guardar(self):
        self.ejecutar(self.guardar)

    def guardar(self):
        d = self.formulario.leer()
        d["horario"] = self.selector.get()
        try:
            if d["tipo"] == "tutoria":
                self.horarios.agregar_tutoria(d, self.codigo_anterior)
            else:
                self.horarios.guardar_clase(d, self.codigo_anterior)
        except CruceHorario as choque:
            VistaSugerencias(self, self.horarios, d, self.codigo_anterior,
                             self.formulario.escribir, choque=choque)
            return
        self.actualizar()
        self.estado.configure(text="Sesión guardada después de revisar reglas y cruces.")

    def al_eliminar(self):
        self.ejecutar(self.eliminar)

    def eliminar(self):
        codigo = self.seleccionado()
        if messagebox.askyesno("Eliminar sesión","¿Eliminar esta clase del horario?",parent=self.winfo_toplevel()):
            self.horarios.eliminar_clase(codigo)
            self.actualizar()




    def al_sugerir(self):
        self.ejecutar(self.abrir_sugerencias)

    def abrir_sugerencias(self):
        d = self.formulario.leer()
        d["horario"] = self.selector.get()
        VistaSugerencias(self, self.horarios, d, self.codigo_anterior, self.formulario.escribir)
