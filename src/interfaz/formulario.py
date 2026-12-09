from tkinter import ttk


class SelectorCodigo(ttk.Combobox):
    """Muestra nombres legibles; el servicio sigue recibiendo identificadores."""
    def __init__(self, padre, opciones, **kwargs):
        self.etiquetas = {}
        super().__init__(padre, **kwargs)
        self.configure(values=opciones)

    def configure(self, cnf=None, **kwargs):
        if "values" in kwargs:
            opciones = kwargs["values"]
            self.etiquetas = dict(opciones) if isinstance(opciones, dict) else {str(v): str(v) for v in opciones}
            kwargs["values"] = list(self.etiquetas.values())
        return super().configure(cnf, **kwargs)

    config = configure

    def get(self):
        texto = super().get()
        return next((codigo for codigo, etiqueta in self.etiquetas.items() if etiqueta == texto), texto)

    def set(self, valor):
        super().set(self.etiquetas.get(str(valor), str(valor)))


class Formulario(ttk.Frame):
    """Recibe campos/opciones. Solo muestra y recoge texto."""
    def __init__(self, padre, campos, columnas=2):
        super().__init__(padre, style="Card.TFrame", padding=14)
        self.entradas = {}
        for indice in range(columnas):
            self.columnconfigure(indice, weight=1, uniform="campos")
        fila = 0
        columna = 0
        for nombre, etiqueta, opciones in campos:
            celda = ttk.Frame(self, style="Card.TFrame", padding=(0, 0, 12, 8))
            celda.grid(row=fila, column=columna, sticky="ew")
            celda.columnconfigure(0, weight=1)
            etiqueta_widget = ttk.Label(celda, text=etiqueta, style="Muted.Card.TLabel")
            etiqueta_widget.grid(row=0, column=0, sticky="w")
            celda.bind("<Configure>", lambda e, w=etiqueta_widget: w.configure(wraplength=max(100, e.width-14)))
            if opciones is None:
                entrada = ttk.Entry(celda, width=18)
            else:
                entrada = SelectorCodigo(celda, opciones, state="readonly", width=12)
            if "clave" in nombre:
                entrada.configure(show="*")
            entrada.grid(row=1, column=0, sticky="ew", pady=(4,0))
            self.entradas[nombre] = entrada
            columna += 1
            if columna == columnas:
                columna = 0
                fila += 1

    def leer(self):
        datos = {}
        for nombre, entrada in self.entradas.items():
            datos[nombre] = entrada.get()
        return datos

    def escribir(self, datos):
        for nombre, entrada in self.entradas.items():
            valor = str(datos.get(nombre, ""))
            if isinstance(entrada, ttk.Combobox):
                entrada.set(valor)
            else:
                entrada.delete(0, "end")
                entrada.insert(0, valor)

    def limpiar(self):
        self.escribir({})
