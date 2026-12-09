from tkinter import ttk, messagebox, simpledialog
from src.interfaz.vista_base import VistaBase
from src.interfaz.formulario import Formulario
from src.interfaz.desplazable import FormularioDesplazable
from src.interfaz.catalogos_config import CATALOGOS_UI, campos_con_opciones


class VistaCatalogos(VistaBase):
    def __init__(self, padre, catalogos, tipos):
        super().__init__(padre)
        self.catalogos = catalogos
        self.tipos = tipos
        self.filas = []
        self.codigo_anterior = None
        barra = ttk.Frame(self)
        barra.pack(fill="x", pady=(0,14))
        ttk.Label(barra,text="Catálogo",style="Titulo.TLabel").pack(side="left")
        nombres = []
        for tipo in tipos:
            nombres.append(CATALOGOS_UI[tipo][0])
        self.selector = ttk.Combobox(barra,values=nombres,state="readonly",width=30)
        self.selector.pack(side="right")
        self.selector.current(0)
        self.selector.bind("<<ComboboxSelected>>", self.al_cambiar)
        ttk.Label(self,text="Franjas: Lunes 08:00-12:00; Martes 14:00-18:00 · Listas de códigos/equipos por comas",style="Muted.TLabel",wraplength=880).pack(anchor="w",pady=(0,10))
        self.zona = ttk.Frame(self)
        self.zona.pack(fill="both",expand=True)
        self.construir()

    def al_cambiar(self, evento=None):
        self.ejecutar(self.construir)

    def construir(self):
        for widget in self.zona.winfo_children():
            widget.destroy()
        self.tipo = self.tipos[self.selector.current()]
        titulo, campos, columnas = CATALOGOS_UI[self.tipo]
        editor = FormularioDesplazable(self.zona)
        editor.canvas.configure(height=220 if len(campos) > 6 else 170)
        editor.pack(fill="x")
        self.formulario = Formulario(editor.contenido, campos_con_opciones(campos,self.catalogos), columnas=3)
        self.formulario.pack(fill="x")
        botones = ttk.Frame(self.zona)
        botones.pack(fill="x",pady=12)
        ttk.Button(botones,text="Nuevo / limpiar",command=self.limpiar).pack(side="left")
        ttk.Button(botones,text="Guardar registro",style="Primary.TButton",command=self.al_guardar).pack(side="left",padx=8)
        ttk.Button(botones,text="Eliminar registro",style="Danger.TButton",command=self.al_eliminar).pack(side="left")
        ttk.Button(botones,text="Actualizar",command=self.al_actualizar).pack(side="left",padx=8)
        if self.tipo == "materias":
            ttk.Button(botones, text="Duplicar materia", command=self.al_duplicar).pack(side="left", padx=8)
        if self.tipo == "paralelos":
            ttk.Button(botones, text="Estimar paralelos", command=self.al_estimar).pack(side="left", padx=8)
        self.crear_tabla(self.zona,columnas)
        self.tabla.bind("<<TreeviewSelect>>",self.cargar)
        self.actualizar()

    def al_actualizar(self):
        self.ejecutar(self.construir)

    def actualizar(self):
        self.filas = self.catalogos.listar(self.tipo)
        self.llenar_tabla(self.filas)
        self.limpiar()
        self.estado.configure(text=str(len(self.filas))+" registros · Las referencias protegen códigos, nombres y oferta. Los recursos admiten ajustes operativos.")

    def limpiar(self):
        self.codigo_anterior = None
        self.formulario.limpiar()
        for codigo in self.tabla.selection():
            self.tabla.selection_remove(codigo)

    def cargar(self, evento=None):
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
        self.catalogos.guardar(self.tipo,self.formulario.leer(),self.codigo_anterior)
        self.construir()
        self.estado.configure(text="Registro guardado.")

    def al_eliminar(self):
        self.ejecutar(self.eliminar)

    def eliminar(self):
        codigo = self.seleccionado()
        if messagebox.askyesno("Eliminar", "¿Eliminar el registro seleccionado?", parent=self.winfo_toplevel()):
            self.catalogos.eliminar(self.tipo,codigo)
            self.construir()


    def al_duplicar(self):
        self.ejecutar(self.duplicar)

    def duplicar(self):
        origen = self.seleccionado()
        padre = self.winfo_toplevel()
        codigo = simpledialog.askstring("Duplicar materia", "Código de la nueva materia:", parent=padre)
        if codigo is None:
            return
        nombre = simpledialog.askstring("Duplicar materia", "Nombre nuevo (opcional):", parent=padre)
        if nombre is None:
            return
        copia = self.catalogos.duplicar_materia(origen, codigo, nombre.strip() or None)
        self.actualizar()
        self.tabla.selection_set(copia.codigo)

    def al_estimar(self):
        self.ejecutar(self.estimar)

    def estimar(self):
        padre = self.winfo_toplevel()
        demanda = simpledialog.askinteger("Estimar paralelos", "Total estimado de estudiantes:", minvalue=1, parent=padre)
        if demanda is None:
            return
        cupo = simpledialog.askinteger("Estimar paralelos", "Cupo máximo estimado por paralelo:", minvalue=1, parent=padre)
        if cupo is not None:
            cantidad = self.catalogos.estimar_paralelos(demanda, cupo)
            messagebox.showinfo("Estimación de demanda",
                                f"Se sugieren {cantidad} paralelos para {demanda} estudiantes.", parent=padre)
