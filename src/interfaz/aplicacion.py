"""Solo navegación y composición visual; recibe servicios y tema desde fuera."""
from tkinter import ttk, messagebox, simpledialog
from src.interfaz.vista_acceso import VistaAcceso
from src.interfaz.vista_usuarios import VistaUsuarios
from src.interfaz.vista_administracion import VistaAdministracion
from src.interfaz.vista_catalogos import VistaCatalogos
from src.interfaz.vista_horarios import VistaHorarios
from src.interfaz.componentes import TarjetaResumen


class Aplicacion(ttk.Frame):
    def __init__(self,raiz,acceso,catalogos,horarios,sesion,tema):
        super().__init__(raiz)
        self.acceso = acceso
        self.catalogos = catalogos
        self.horarios = horarios
        self.sesion = sesion
        self.tema = tema
        self.raiz = raiz
        self.pack(fill="both",expand=True)
        raiz.title("GEHA v2.2 · Oferta académica y planificación asistida")
        ancho = min(1280, raiz.winfo_screenwidth() - 40)
        alto = min(830, raiz.winfo_screenheight() - 85)
        raiz.geometry(f"{max(970, ancho)}x{max(660, alto)}")
        raiz.minsize(970, 660)
        self.seccion = "Resumen"
        self.mostrar_acceso()

    def preparar(self):
        for widget in self.winfo_children():
            widget.destroy()
        self.lateral = ttk.Frame(self,style="Sidebar.TFrame",padding=16,width=210)
        self.lateral.pack(side="left",fill="y")
        self.lateral.pack_propagate(False)
        ttk.Label(self.lateral,text="G.E.H.A.",style="Brand.Sidebar.TLabel").pack(anchor="w",pady=(15,5))
        ttk.Label(self.lateral,text="PLANIFICACIÓN ACADÉMICA",style="Muted.Sidebar.TLabel").pack(anchor="w")
        ttk.Separator(self.lateral).pack(fill="x",pady=22)
        usuario = self.sesion.usuario
        if usuario is not None:
            ttk.Label(self.lateral,text=usuario.nombre,style="Sidebar.TLabel",wraplength=160).pack(anchor="w")
            ttk.Label(self.lateral,text=usuario.rol,style="Muted.Sidebar.TLabel").pack(anchor="w",pady=(4,18))
            if usuario.permite("usuarios"):
                ttk.Button(self.lateral,text="Cuentas",style="Sidebar.TButton",command=self.mostrar_usuarios).pack(fill="x",pady=4)
                ttk.Button(self.lateral, text="Administración", style="Sidebar.TButton",
                           command=self.mostrar_administracion).pack(fill="x", pady=4)
            else:
                if usuario.facultad:
                    ttk.Label(self.lateral, text=f"Facultad {usuario.facultad}", style="Muted.Sidebar.TLabel",
                              wraplength=160).pack(anchor="w", pady=(0, 7))
                ttk.Button(self.lateral,text="Resumen",style="Sidebar.TButton",command=self.mostrar_inicio).pack(fill="x",pady=4)
                ttk.Button(self.lateral,text="Oferta académica",style="Sidebar.TButton",command=self.mostrar_oferta).pack(fill="x",pady=4)
                ttk.Button(self.lateral,text="Recursos",style="Sidebar.TButton",command=self.mostrar_recursos).pack(fill="x",pady=4)
                ttk.Button(self.lateral,text="Horarios",style="Sidebar.TButton",command=self.mostrar_horarios).pack(fill="x",pady=4)
        if usuario is not None:
            ttk.Button(self.lateral, text="Notificaciones", style="Sidebar.TButton",
                       command=self.mostrar_notificaciones).pack(fill="x", pady=4)
        pie = ttk.Frame(self.lateral,style="Sidebar.TFrame")
        pie.pack(side="bottom",fill="x")
        self.boton_tema = ttk.Button(pie,style="Sidebar.TButton",command=self.cambiar_tema)
        self.boton_tema.pack(fill="x",pady=8)
        self.texto_tema()
        if usuario is not None:
            ttk.Button(pie, text="Cambiar contraseña", style="Sidebar.TButton",
                       command=self.al_cambiar_clave).pack(fill="x", pady=(0, 8))
            ttk.Button(pie,text="Cerrar sesión",style="Sidebar.TButton",command=self.mostrar_acceso).pack(fill="x")
        for widget in self.lateral.winfo_children():
            if isinstance(widget, ttk.Button) and widget.cget("text") == self.seccion:
                widget.configure(style="Selected.Sidebar.TButton")
        self.contenido = ttk.Frame(self,padding=20)
        self.contenido.pack(side="left",fill="both",expand=True)
        if usuario is not None and usuario.permite("materias"):
            facultad = next((f["nombre"] for f in self.catalogos.listar("facultades") if f["codigo"] == usuario.facultad), "Coordinación institucional")
            contexto = ttk.Frame(self.contenido)
            contexto.pack(fill="x", pady=(0, 16))
            ttk.Label(contexto, text=facultad.upper(), style="Accent.TLabel", wraplength=660).pack(side="left")
            ttk.Label(contexto, text="ASISTIDO · DECISIÓN HUMANA", style="Muted.TLabel").pack(side="right")

    def mostrar_notificaciones(self):
        from tkinter import Toplevel
        ventana = Toplevel(self)
        ventana.title("Notificaciones de horarios")
        ventana.transient(self.raiz)
        panel = ttk.Frame(ventana, padding=18)
        panel.pack(fill="both", expand=True)
        ttk.Label(panel, text="Cambios de estado", style="Titulo.TLabel").pack(anchor="w")
        filas = self.horarios.listar_notificaciones()
        tabla = ttk.Treeview(panel, columns=("horario", "estado", "fecha"), show="headings")
        for clave, titulo in (("horario", "Horario"), ("estado", "Estado"), ("fecha", "Fecha (UTC)")):
            tabla.heading(clave, text=titulo)
        for fila in filas:
            tabla.insert("", "end", values=(fila["horario"], fila["estado"], fila["fecha"]))
        tabla.pack(fill="both", expand=True, pady=8)
        if not filas:
            ttk.Label(panel, text="Todavía no tienes notificaciones.").pack(anchor="w")

    def texto_tema(self):
        if self.tema.nombre == "claro":
            self.boton_tema.configure(text="Activar tema oscuro")
        else:
            self.boton_tema.configure(text="Activar tema claro")

    def cambiar_tema(self):
        self.tema.alternar()
        self.texto_tema()

    def ejecutar(self,accion):
        try:
            accion()
        except (ValueError,PermissionError) as error:
            messagebox.showwarning("Revisa los datos",str(error),parent=self.raiz)

    def mostrar_acceso(self):
        self.acceso.cerrar_sesion()
        self.preparar()
        self.vista = VistaAcceso(self.contenido,self.acceso,self.al_ingresar)
        self.vista.pack(fill="both",expand=True)

    def al_ingresar(self):
        if self.sesion.usuario is None:
            self.mostrar_acceso()
        elif self.sesion.usuario.permite("usuarios"):
            self.mostrar_usuarios()
        else:
            self.mostrar_inicio()

    def mostrar_usuarios(self):
        self.ejecutar(self._usuarios)

    def _usuarios(self):
        self.seccion = "Cuentas"
        self.sesion.exigir("usuarios")
        self.preparar()
        self.vista = VistaUsuarios(self.contenido,self.acceso)
        self.vista.pack(fill="both",expand=True)

    def mostrar_inicio(self):
        self.ejecutar(self._inicio)

    def _inicio(self):
        self.seccion = "Resumen"
        self.sesion.exigir("materias")
        self.preparar()
        from src.interfaz.vista_inicio import VistaInicio
        self.vista = VistaInicio(self.contenido, self.catalogos, self.horarios, self.mostrar_horarios,
                                self.mostrar_oferta, self.mostrar_recursos)
        self.vista.pack(fill="both", expand=True)

    def mostrar_oferta(self):
        self.ejecutar(self._oferta)

    def _oferta(self):
        self.seccion = "Oferta académica"
        self.sesion.exigir("materias")
        self.preparar()
        self.vista = VistaCatalogos(self.contenido,self.catalogos,("facultades","materias","carreras","periodos","paralelos"))
        self.vista.pack(fill="both",expand=True)

    def mostrar_recursos(self):
        self.ejecutar(self._recursos)

    def _recursos(self):
        self.seccion = "Recursos"
        self.sesion.exigir("materias")
        self.preparar()
        self.vista = VistaCatalogos(self.contenido,self.catalogos,("profesores","espacios","personal","bloques"))
        self.vista.pack(fill="both",expand=True)

    def mostrar_horarios(self):
        self.ejecutar(self._horarios)

    def _horarios(self):
        self.seccion = "Horarios"
        self.sesion.exigir("materias")
        self.preparar()
        self.vista = VistaHorarios(self.contenido,self.horarios,self.catalogos)
        self.vista.pack(fill="both",expand=True)


    def mostrar_administracion(self):
        self.ejecutar(self._administracion)

    def _administracion(self):
        self.seccion = "Administración"
        self.sesion.exigir("usuarios")
        self.preparar()
        self.vista = VistaAdministracion(self.contenido, self.acceso, self.mostrar_acceso)
        self.vista.pack(fill="both", expand=True)

    def al_cambiar_clave(self):
        self.ejecutar(self.cambiar_clave)

    def cambiar_clave(self):
        actual = simpledialog.askstring("Cambiar contraseña", "Contraseña actual:", show="*", parent=self.raiz)
        if actual is None:
            return
        nueva = simpledialog.askstring("Cambiar contraseña", "Nueva contraseña (mínimo 8 caracteres):",
                                      show="*", parent=self.raiz)
        if nueva is None:
            return
        confirmacion = simpledialog.askstring("Cambiar contraseña", "Repite la nueva contraseña:",
                                            show="*", parent=self.raiz)
        if confirmacion is None:
            return
        if nueva != confirmacion:
            raise ValueError("Las dos contraseñas nuevas deben coincidir.")
        self.acceso.cambiar_clave(actual, nueva)
        messagebox.showinfo("Contraseña actualizada", "La nueva contraseña se guardó.", parent=self.raiz)
