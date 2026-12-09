"""Comprobaciones comunes. No conocen SQLite ni Tkinter."""
from datetime import date


def texto_obligatorio(valor, campo):
    texto = str(valor).strip() if valor is not None else ""
    if not texto:
        raise ValueError(campo + " es obligatorio.")
    return texto


def codigo_valido(valor):
    codigo = texto_obligatorio(valor, "Código").upper()
    if "," in codigo or any(caracter in codigo for caracter in "\r\n\t"):
        raise ValueError("El código no puede contener comas, tabulaciones ni saltos de línea.")
    return codigo


def entero_positivo(valor, campo):
    if type(valor) is not int or valor < 1:
        raise ValueError(campo + " debe ser un entero mayor que cero.")
    return valor


def lista_textos(texto):
    elementos = []
    for parte in texto.split(","):
        valor = parte.strip().upper()
        if valor and valor not in elementos:
            elementos.append(valor)
    return elementos


def revisar_fechas(inicio, fin):
    try:
        primera = date.fromisoformat(inicio)
        ultima = date.fromisoformat(fin)
    except ValueError:
        raise ValueError("Usa fechas reales con formato AAAA-MM-DD.")
    if ultima < primera:
        raise ValueError("La fecha final no puede ser anterior a la inicial.")
