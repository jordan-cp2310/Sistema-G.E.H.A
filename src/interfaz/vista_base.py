from tkinter import ttk, messagebox


class VistaBase(ttk.Frame):
    """Controles comunes. No importa SQLite ni construye servicios."""
    def __init__(self, padre):
        super().__init__(padre)
        self.tabla = None
        self.columnas = ()
        self.estado = ttk.Label(self, style="Muted.TLabel", wraplength=900)
        self.estado.pack(side="bottom", anchor="w", pady=(10,0))

    def ejecutar(self, accion):
        try:
            accion()
        except (ValueError, PermissionError) as error:
            messagebox.showwarning("Revisa los datos", str(error), parent=self.winfo_toplevel())

    def crear_tabla(self, padre, columnas):
        self.columnas = columnas
        marco = ttk.Frame(padre)
        marco.pack(fill="both", expand=True)
        self.tabla = ttk.Treeview(marco, columns=columnas, show="headings", selectmode="browse", height=5)
        for columna in columnas:
            self.tabla.heading(columna, text=columna.replace("_", " ").capitalize())
            self.tabla.column(columna, width=180 if columna in ("nombre", "materia", "profesor", "aula") else 100, minwidth=65)
        vertical = ttk.Scrollbar(marco, orient="vertical", command=self.tabla.yview)
        horizontal = ttk.Scrollbar(marco, orient="horizontal", command=self.tabla.xview)
        self.tabla.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
        marco.columnconfigure(0, weight=1)
        marco.rowconfigure(0, weight=1)
        self.tabla.grid(row=0, column=0, sticky="nsew")
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal.grid(row=1, column=0, sticky="ew")

    def llenar_tabla(self, filas):
        for codigo in self.tabla.get_children():
            self.tabla.delete(codigo)
        for fila in filas:
            valores = []
            for campo in self.columnas:
                valores.append(fila[campo])
            self.tabla.insert("", "end", iid=str(fila["codigo"]), values=valores)

    def seleccionado(self):
        valores = self.tabla.selection()
        if not valores:
            raise ValueError("Selecciona una fila de la tabla.")
        return valores[0]
