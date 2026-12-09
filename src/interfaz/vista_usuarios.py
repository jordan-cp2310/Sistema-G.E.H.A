from tkinter import ttk, messagebox, simpledialog, Toplevel, BooleanVar
from src.interfaz.vista_base import VistaBase
from src.interfaz.formulario import Formulario


class VistaUsuarios(VistaBase):
    def __init__(self, padre, acceso):
        super().__init__(padre)
        self.acceso = acceso
        ttk.Label(self, text="Cuentas de planificadores", style="Titulo.TLabel").pack(anchor="w", pady=(0,14))
        self.formulario = Formulario(self, (("nombre","Nombre",None),("cuenta","Cuenta",None),("clave","Contraseña",None)))
        self.formulario.pack(fill="x")
        botones = ttk.Frame(self)
        botones.pack(fill="x", pady=12)
        ttk.Button(botones,text="Crear planificador",style="Primary.TButton",command=self.al_crear).pack(side="left")
        ttk.Button(botones,text="Desactivar cuenta",command=self.al_desactivar).pack(side="left",padx=8)
        ttk.Button(botones, text="Permisos", command=self.al_permisos).pack(side="left", padx=8)
        ttk.Button(botones, text="Restablecer contraseña", command=self.al_restablecer).pack(side="left")
        ttk.Button(botones, text="Asignar facultad", command=self.al_asignar).pack(side="left", padx=8)
        self.crear_tabla(self, ("codigo", "nombre", "cuenta", "facultad", "activo", "puede_aprobar", "puede_exportar"))
        self.actualizar()

    def actualizar(self):
        filas = self.acceso.listar_planificadores()
        self.filas = {str(fila["codigo"]): fila for fila in filas}
        self.llenar_tabla(filas)
        self.estado.configure(text=str(len(filas))+" cuentas · Activo: 1 sí / 0 no")

    def al_crear(self):
        self.ejecutar(self.crear)

    def crear(self):
        d = self.formulario.leer()
        self.acceso.crear_planificador(d["nombre"],d["cuenta"],d["clave"])
        self.formulario.limpiar()
        self.actualizar()

    def al_desactivar(self):
        self.ejecutar(self.desactivar)

    def desactivar(self):
        codigo = self.seleccionado()
        if messagebox.askyesno("Desactivar", "¿Desactivar esta cuenta?", parent=self.winfo_toplevel()):
            self.acceso.desactivar(int(codigo))
            self.actualizar()


    def al_permisos(self):
        self.ejecutar(self.permisos)

    def permisos(self):
        codigo = self.seleccionado()
        fila = self.filas[codigo]
        dialogo = Toplevel(self)
        dialogo.title("Permisos del planificador")
        dialogo.transient(self.winfo_toplevel())
        marco = ttk.Frame(dialogo, padding=18)
        marco.pack(fill="both", expand=True)
        ttk.Label(marco, text=f"Cuenta {fila['cuenta']}").pack(anchor="w", pady=(0, 8))
        aprobar = BooleanVar(dialogo, value=fila["puede_aprobar"])
        exportar = BooleanVar(dialogo, value=fila["puede_exportar"])
        ttk.Checkbutton(marco, text="Registrar aprobación interna", variable=aprobar).pack(anchor="w")
        ttk.Checkbutton(marco, text="Exportar horarios a PDF", variable=exportar).pack(anchor="w")
        def guardar():
            self.acceso.cambiar_permisos(int(codigo), aprobar.get(), exportar.get())
            dialogo.destroy()
            self.actualizar()

        def al_guardar():
            self.ejecutar(guardar)

        ttk.Button(marco, text="Guardar permisos", command=al_guardar).pack(anchor="e", pady=(12, 0))
        dialogo.grab_set()
        dialogo.focus_set()

    def al_restablecer(self):
        self.ejecutar(self.restablecer)

    def restablecer(self):
        codigo = int(self.seleccionado())
        padre = self.winfo_toplevel()
        clave = simpledialog.askstring("Restablecer contraseña", "Nueva contraseña temporal (mínimo 8 caracteres):",
                                      show="*", parent=padre)
        if clave is not None:
            self.acceso.restablecer_clave(codigo, clave)
            messagebox.showinfo("Contraseña actualizada", "El planificador puede cambiarla al iniciar sesión.", parent=padre)


    def al_asignar(self):
        self.ejecutar(self.asignar)

    def asignar(self):
        codigo = self.seleccionado()
        opciones = self.acceso.listar_facultades()
        if not opciones:
            raise ValueError("Primero registra una facultad desde la cuenta de planificación.")
        dialogo = Toplevel(self)
        dialogo.title("Facultad")
        dialogo.transient(self.winfo_toplevel())
        marco = ttk.Frame(dialogo, padding=18)
        marco.pack(fill="both", expand=True)
        opciones = {f"{fila['codigo']} · {fila['nombre']}": fila["codigo"] for fila in opciones}
        combo = ttk.Combobox(marco, values=list(opciones), state="readonly", width=48)
        combo.current(0)
        combo.pack(fill="x")

        def guardar():
            self.acceso.asignar_facultad(int(codigo), opciones[combo.get()])
            dialogo.destroy()
            self.actualizar()

        def al_guardar():
            self.ejecutar(guardar)

        ttk.Button(marco, text="Asignar", command=al_guardar).pack(anchor="e", pady=(10, 0))
        dialogo.grab_set()
        combo.focus_set()
