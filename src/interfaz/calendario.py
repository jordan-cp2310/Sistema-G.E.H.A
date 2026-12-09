"""Calendario temporal desplazable. Las sesiones simultáneas usan carriles."""
import tkinter as tk
from tkinter import ttk, font
from src.modelos.bloque_horario import DIAS, minutos


class CalendarioSemanal(ttk.Frame):
    def __init__(self, padre):
        super().__init__(padre)
        self.filas = []
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        self.canvas = tk.Canvas(self, highlightthickness=0)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        vertical = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal = ttk.Scrollbar(self, orient="horizontal", command=self.canvas.xview)
        horizontal.grid(row=1, column=0, sticky="ew")
        self.canvas.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
        self.detalle = ttk.Label(self, text="Teoría · Práctica · Tutoría | Selecciona una sesión para ver el detalle.",
                                 style="Muted.TLabel", wraplength=850)
        self.detalle.grid(row=2, column=0, sticky="ew", pady=8)
        self.canvas.bind("<Configure>", self.dibujar)
        self.bind("<<ThemeChanged>>", self.dibujar)
        self.canvas.bind("<MouseWheel>", lambda e: self.canvas.yview_scroll(-int(e.delta / 120), "units"))

    def llenar_tabla(self, filas):
        self.filas = list(filas)
        self.dibujar()

    def dibujar(self, evento=None):
        c = self.canvas
        c.delete("all")
        estilo = ttk.Style(self)
        fondo = estilo.lookup("Card.TFrame", "background") or "white"
        texto = estilo.lookup("TLabel", "foreground") or "#17243B"
        linea = estilo.lookup("TEntry", "bordercolor") or "#D7DFEC"
        c.configure(background=fondo)
        dias = list(DIAS[:5]) + [d for d in DIAS[5:] if any(f["dia"] == d for f in self.filas)]
        ancho = max(c.winfo_width(), 800)
        col = (ancho - 62) / len(dias)
        inicio = min((minutos(f["inicio"]) // 60 * 60 for f in self.filas), default=480)
        fin = max((minutos(f["fin"]) for f in self.filas), default=780)
        fin = max(fin, inicio + 180)
        escala = 1.55
        alto = (fin-inicio) * escala + 65
        c.configure(scrollregion=(0, 0, ancho, alto))
        familia = font.nametofont("TkDefaultFont").actual("family")
        fuente = font.Font(family=familia, size=9)
        def acortar(texto, anchura):
            texto = str(texto)
            if fuente.measure(texto) <= anchura:
                return texto
            while texto and fuente.measure(texto + "…") > anchura:
                texto = texto[:-1]
            return texto + "…"
        for t in range(inicio, fin + 60, 60):
            y = 46 + (t-inicio)*escala
            c.create_line(62, y, ancho, y, fill=linea)
            c.create_text(8, y, text=f"{t//60:02}:{t%60:02}", anchor="w", fill=texto, font=(familia, 9))
        for i, dia in enumerate(dias):
            x = 62+i*col
            c.create_text(x+12, 20, text=dia.upper(), anchor="w", fill=texto, font=(familia, 9, "bold"))
            c.create_line(x, 40, x, alto, fill=linea)
            filas = sorted((f for f in self.filas if f["dia"] == dia), key=lambda f: minutos(f["inicio"]))
            # Partition overlapping intervals into groups, then reusable lanes.
            grupos = []
            limite = -1
            for f in filas:
                if minutos(f["inicio"]) >= limite:
                    grupos.append([])
                grupos[-1].append(f)
                limite = max(limite, minutos(f["fin"]))
            for grupo in grupos:
                fines, ubicaciones = [], []
                for f in grupo:
                    carril = next((n for n, hasta in enumerate(fines) if hasta <= minutos(f["inicio"])), len(fines))
                    if carril == len(fines):
                        fines.append(0)
                    fines[carril] = minutos(f["fin"])
                    ubicaciones.append((f, carril))
                for f, carril in ubicaciones:
                    w = col/len(fines)
                    x1, x2 = x+carril*w+4, x+(carril+1)*w-4
                    y1 = 48+(minutos(f["inicio"])-inicio)*escala
                    y2 = 44+(minutos(f["fin"])-inicio)*escala
                    color = {"teoria": "#E1F1F6", "practica": "#E2F1E7", "tutoria": "#F5EBDD"}[f["tipo"]]
                    borde = {"teoria": "#087F8C", "practica": "#278251", "tutoria": "#A66C17"}[f["tipo"]]
                    tag = f"sesion_{f['codigo']}"
                    c.create_rectangle(x1, y1, x2, y2, fill=color, outline=borde, tags=tag)
                    lineas = [f"{f['inicio']}–{f['fin']}", f.get("materia_nombre", f["materia"]),
                              f"{f['paralelo']} · {f['aula']}", f["tipo"].capitalize()]
                    for n, texto_linea in enumerate(lineas):
                        if y1+10+n*17+10 < y2:
                            c.create_text(x1+7, y1+10+n*17, text=acortar(texto_linea, w-23), anchor="nw",
                                          fill="#173C47", font=(familia, 9, "bold" if n == 1 else "normal"), tags=tag)
                    c.tag_bind(tag, "<Button-1>", lambda e, fila=f: self.ver_detalle(fila))
        if not self.filas:
            c.create_text(90, 80, anchor="nw", text="Sin sesiones para estos filtros.", fill=texto, font=(familia, 12))

    def ver_detalle(self, fila):
        self.detalle.configure(text=f"{fila['dia']} {fila['inicio']}–{fila['fin']} · {fila.get('materia_nombre', fila['materia'])} · "
                               f"{fila['paralelo']} · {fila.get('profesor_nombre', fila['profesor'])} · {fila.get('aula_nombre', fila['aula'])}")
