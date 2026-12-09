"""Contenedor para formularios que exceden la altura disponible."""
import tkinter as tk
from tkinter import ttk


class FormularioDesplazable(ttk.Frame):
    def __init__(self, padre):
        super().__init__(padre)
        self.canvas = tk.Canvas(self, height=180, width=320, highlightthickness=0)
        barra = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        barra.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.canvas.configure(yscrollcommand=barra.set)
        self.contenido = ttk.Frame(self.canvas, style="Card.TFrame")
        ventana = self.canvas.create_window(0, 0, window=self.contenido, anchor="nw")
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfigure(ventana, width=e.width))
        self.contenido.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<MouseWheel>", lambda e: self.canvas.yview_scroll(-int(e.delta/120), "units"))
        self.bind("<<ThemeChanged>>", self.actualizar_tema)
        self.actualizar_tema()

    def actualizar_tema(self, evento=None):
        self.canvas.configure(background=ttk.Style(self).lookup("Card.TFrame", "background") or "white")
