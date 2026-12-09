"""Colores y estilos: solo presentación, sin consultas ni permisos."""
from tkinter import font, ttk


class Tema:
    def __init__(self, ventana):
        self.ventana = ventana
        self.nombre = "claro"
        disponibles = set(font.families(ventana))
        familias = ("Segoe UI", "DejaVu Sans", "Arial")
        self.fuente = next((familia for familia in familias if familia in disponibles),
                           font.nametofont("TkDefaultFont", root=ventana).actual("family"))
        self.estilo = ttk.Style(ventana)
        self.estilo.theme_use("clam")
        self.aplicar()

    def alternar(self):
        if self.nombre == "claro":
            self.nombre = "oscuro"
        else:
            self.nombre = "claro"
        self.aplicar()

    def aplicar(self):
        if self.nombre == "claro":
            self.colores = {"fondo": "#F3F6F8", "tarjeta": "#FFFFFF",
                "texto": "#17243B", "suave": "#52627A", "borde": "#D7DFEC",
                "acento": "#087F8C", "hover": "#056774", "fila": "#F0F4FA"}
        else:
            self.colores = {"fondo": "#111A2B", "tarjeta": "#1B2940",
                "texto": "#F0F4FC", "suave": "#B3C2D9", "borde": "#354762",
                "acento": "#426DEB", "hover": "#3459CB", "fila": "#22324A"}
        c = self.colores
        s = self.estilo
        self.ventana.configure(background=c["fondo"])
        s.configure("TFrame", background=c["fondo"])
        s.configure("Card.TFrame", background=c["tarjeta"])
        s.configure("TLabel", background=c["fondo"], foreground=c["texto"], font=(self.fuente, 10))
        s.configure("Muted.TLabel", foreground=c["suave"])
        s.configure("Titulo.TLabel", font=(self.fuente, 22, "bold"))
        s.configure("Card.TLabel", background=c["tarjeta"])
        s.configure("Muted.Card.TLabel", foreground=c["suave"])
        s.configure("Warning.Card.TLabel", foreground="#A9233B" if self.nombre == "claro" else "#FF9AAF",
                    font=(self.fuente, 13, "bold"))
        s.configure("Heading.Card.TLabel", font=(self.fuente, 13, "bold"))
        s.configure("Number.Card.TLabel", font=(self.fuente, 25, "bold"), foreground=c["texto"])
        s.configure("Sidebar.TFrame", background="#102C3A")
        s.configure("Sidebar.TLabel", background="#102C3A", foreground="#FFFFFF")
        s.configure("Brand.Sidebar.TLabel", font=(self.fuente, 25, "bold"))
        s.configure("Muted.Sidebar.TLabel", foreground="#BECEE7")
        s.configure("TEntry", font=(self.fuente, 10), fieldbackground=c["tarjeta"], foreground=c["texto"],
                    insertcolor=c["texto"], bordercolor=c["borde"], padding=6)
        s.map("TEntry", bordercolor=[("focus", c["acento"])])
        s.configure("TButton", font=(self.fuente, 10), padding=(8, 8),
                    background=c["tarjeta"], foreground=c["texto"], bordercolor=c["borde"])
        s.map("TButton", background=[("active", c["fila"])])
        s.configure("Primary.TButton", background=c["acento"], foreground="#FFFFFF", borderwidth=0)
        s.map("Primary.TButton", background=[("active", c["hover"])], foreground=[("active", "#FFFFFF")])
        s.configure("Danger.TButton", foreground="#B91C3C")
        if self.nombre == "oscuro":
            s.configure("Danger.TButton", foreground="#FFADB9")
        s.configure("Sidebar.TButton", background="#183C4B", foreground="#FFFFFF", borderwidth=0)
        s.map("Sidebar.TButton", background=[("active", "#245365")], foreground=[("active", "#FFFFFF")])
        s.configure("Treeview", background=c["tarjeta"], fieldbackground=c["tarjeta"],
                    foreground=c["texto"], rowheight=36, font=(self.fuente, 10), borderwidth=0)
        s.configure("Treeview.Heading", background=c["fila"], foreground=c["suave"],
                    font=(self.fuente, 10, "bold"), padding=10, relief="flat")
        s.map("Treeview", background=[("selected", c["acento"])], foreground=[("selected", "#FFFFFF")])
        s.map("Treeview.Heading", background=[("active", c["fila"])])
        s.configure("TCombobox", fieldbackground=c["tarjeta"], foreground=c["texto"], padding=6)
        s.map("TCombobox", fieldbackground=[("readonly",c["tarjeta"])], foreground=[("readonly",c["texto"])])
        s.configure("TNotebook", background=c["fondo"], borderwidth=0)
        s.configure("TNotebook.Tab", font=(self.fuente, 10), background=c["fila"], foreground=c["texto"], padding=(12,10))
        s.map("TNotebook.Tab", background=[("selected",c["tarjeta"])])
        s.configure("Section.TLabel", font=(self.fuente, 12, "bold"))
        s.configure("Accent.TLabel", foreground=c["acento"] if self.nombre == "claro" else "#80D5DC", font=(self.fuente, 10, "bold"))
        s.configure("Selected.Sidebar.TButton", background="#087F8C", foreground="#FFFFFF")
        s.configure("Horizontal.TProgressbar", background=c["acento"], troughcolor=c["borde"], borderwidth=0)
        s.configure("TScrollbar", background=c["borde"], troughcolor=c["tarjeta"], borderwidth=0)
