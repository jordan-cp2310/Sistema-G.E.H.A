import argparse
from pathlib import Path
import tkinter as tk
from tkinter import messagebox

from src.ensamblaje import crear_servicios
from src.interfaz.tema import Tema
from src.interfaz.aplicacion import Aplicacion


def iniciar(demo=False):
    nombre = "geha_demo.db" if demo else "geha.db"
    ruta = Path(__file__).resolve().parent / "data" / nombre
    raiz = tk.Tk()
    raiz.withdraw()
    conexion = None
    try:
        conexion, acceso, catalogos, horarios, sesion = crear_servicios(ruta)
        if demo and acceso.necesita_configuracion():
            from demo_geha import preparar_demostracion
            from demo_facultades import preparar_multifacultad
            # Si la carga de ejemplo falla, la próxima apertura puede volver a intentarla.
            with conexion.transaccion():
                preparar_demostracion(acceso, catalogos, horarios)
                preparar_multifacultad(acceso, catalogos, horarios)
        tema = Tema(raiz)
        Aplicacion(raiz, acceso, catalogos, horarios, sesion, tema)
        if demo:
            raiz.title(raiz.title() + " · Demostración")
        raiz.deiconify()
        raiz.mainloop()
    except (ValueError, OSError) as error:
        messagebox.showerror("No se pudo abrir GEHA", str(error), parent=raiz)
        raiz.destroy()
    finally:
        if conexion is not None:
            conexion.cerrar()


if __name__ == "__main__":
    argumentos = argparse.ArgumentParser(description="Gestión y Elaboración de Horarios Académicos")
    argumentos.add_argument("--demo", action="store_true", help="Abre una base separada con datos ficticios")
    iniciar(argumentos.parse_args().demo)
