from tkinter import ttk, messagebox
from src.interfaz.vista_base import VistaBase
from src.interfaz.formulario import Formulario


class VistaAcceso(VistaBase):
    def __init__(self, padre, acceso, al_ingresar):
        super().__init__(padre)
        self.acceso = acceso
        self.al_ingresar = al_ingresar
        self.inicial = acceso.necesita_configuracion()
        campos = [("cuenta","Cuenta",None),("clave","Contraseña",None)]
        titulo = "Iniciar sesión"
        if self.inicial:
            titulo = "Crear administrador"
            campos = [("nombre","Nombre",None),("cuenta","Cuenta",None),("clave","Contraseña",None),("clave_repetida","Repetir contraseña",None)]
        bloque = ttk.Frame(self)
        bloque.place(relx=0.5, rely=0.43, anchor="center", width=460)
        ttk.Label(bloque, text="HORARIOS ACADÉMICOS", style="Accent.TLabel").pack(anchor="w", pady=(0, 12))
        ttk.Label(bloque, text="Organiza tu facultad", style="Titulo.TLabel").pack(anchor="w")
        ttk.Label(bloque, text="Valida recursos, compara alternativas y aprueba cada versión con criterio académico.",
                  wraplength=440, style="Muted.TLabel").pack(anchor="w", pady=(12, 24))
        ttk.Label(bloque, text=titulo, style="Titulo.TLabel").pack(anchor="w", pady=(8,20))
        self.formulario = Formulario(bloque, campos, columnas=1)
        self.formulario.pack(fill="x")
        ttk.Button(bloque, text=titulo, style="Primary.TButton", command=self.al_acceder).pack(anchor="w", pady=18)
        self.estado.configure(text="Acceso autorizado · La primera apertura configura esta computadora.")

    def al_acceder(self):
        self.ejecutar(self.acceder)

    def acceder(self):
        datos = self.formulario.leer()
        if self.inicial:
            if datos["clave"] != datos["clave_repetida"]:
                raise ValueError("Las contraseñas no coinciden.")
            self.acceso.configurar_administrador(datos["nombre"], datos["cuenta"], datos["clave"])
            messagebox.showinfo("Cuenta creada", "Ya puedes iniciar sesión.", parent=self.winfo_toplevel())
        else:
            self.acceso.iniciar_sesion(datos["cuenta"], datos["clave"])
        self.al_ingresar()
