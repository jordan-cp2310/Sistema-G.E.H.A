from tkinter import ttk, filedialog, messagebox

from src.interfaz.formulario import Formulario
from src.interfaz.vista_base import VistaBase


class VistaAdministracion(VistaBase):
    def __init__(self, padre, acceso, al_restaurar):
        super().__init__(padre)
        self.acceso = acceso
        self.al_restaurar = al_restaurar
        ttk.Label(self, text="Configuración y respaldo", style="Titulo.TLabel").pack(anchor="w", pady=(0, 14))
        campos = (("institucion", "Institución en los PDF", None), ("campus", "Campus", None))
        self.formulario = Formulario(self, campos)
        self.formulario.pack(fill="x")
        self.formulario.escribir(self.acceso.configuracion())
        barra = ttk.Frame(self)
        barra.pack(fill="x", pady=12)
        ttk.Button(barra, text="Guardar configuración", style="Primary.TButton", command=self.al_guardar).pack(side="left")
        ttk.Button(barra, text="Guardar copia", command=self.al_copiar).pack(side="left", padx=8)
        ttk.Button(barra, text="Restaurar copia", style="Danger.TButton", command=self.al_restaurar_copia).pack(side="left")
        ttk.Label(self, text="Bitácora de cambios", style="Titulo.TLabel").pack(anchor="w", pady=(0, 10))
        self.crear_tabla(self, ("fecha", "cuenta", "accion", "detalle"))
        self.tabla.column("detalle", width=390)
        self.actualizar()

    def actualizar(self):
        self.llenar_tabla(self.acceso.bitacora())
        self.estado.configure(text="Se muestran los 300 cambios más recientes.")

    def al_guardar(self):
        self.ejecutar(self.guardar)

    def guardar(self):
        self.acceso.cambiar_configuracion(**self.formulario.leer())
        self.actualizar()
        self.estado.configure(text="Configuración guardada.")

    def al_copiar(self):
        self.ejecutar(self.copiar)

    def copiar(self):
        padre = self.winfo_toplevel()
        ruta = filedialog.asksaveasfilename(parent=padre, defaultextension=".db",
                                          filetypes=(("Copia SQLite", "*.db"),), initialfile="Respaldo_GEHA.db")
        if ruta:
            self.acceso.guardar_copia(ruta)
            self.actualizar()
            messagebox.showinfo("Copia guardada", "El respaldo incluye cuentas y datos académicos.", parent=padre)

    def al_restaurar_copia(self):
        self.ejecutar(self.restaurar)

    def restaurar(self):
        padre = self.winfo_toplevel()
        ruta = filedialog.askopenfilename(parent=padre, filetypes=(("Copia SQLite", "*.db"),))
        if ruta and messagebox.askyesno(
                "Restaurar copia", "Se sustituirán los datos y cuentas locales con los de la copia. "
                "Necesitarás iniciar sesión con una cuenta del respaldo. ¿Continuar?", parent=padre):
            self.acceso.recuperar_copia(ruta)
            self.al_restaurar()
            messagebox.showinfo("Copia restaurada", "Inicia sesión con una cuenta del respaldo.", parent=padre)
