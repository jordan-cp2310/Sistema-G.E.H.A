"""Intervalo semanal y conversión sencilla de HH:MM a minutos."""
from src.modelos.validaciones import codigo_valido, texto_obligatorio

DIAS = ("Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo")


def minutos(hora):
    partes = hora.split(":")
    if len(partes) != 2:
        raise ValueError("Escribe las horas como HH:MM, por ejemplo 08:30.")
    try:
        horas = int(partes[0])
        minuto = int(partes[1])
    except ValueError:
        raise ValueError("La hora debe contener números.")
    if horas < 0 or horas > 23 or minuto < 0 or minuto > 59:
        raise ValueError("La hora está fuera del rango 00:00 a 23:59.")
    return horas * 60 + minuto


class BloqueHorario:
    def __init__(self, codigo, dia, inicio, fin):
        self.codigo = codigo_valido(codigo)
        self.dia = texto_obligatorio(dia, "Día").capitalize()
        if self.dia not in DIAS:
            raise ValueError("Elige un día de Lunes a Domingo, con sus tildes.")
        self.cambiar_horas(inicio, fin)

    def cambiar_horas(self, inicio, fin):
        if minutos(fin) <= minutos(inicio):
            raise ValueError("La hora final debe ser posterior a la inicial.")
        self.inicio = inicio.strip()
        self.fin = fin.strip()

    @property
    def duracion(self):
        return minutos(self.fin) - minutos(self.inicio)

    def calcular_duracion(self):
        return self.duracion

    def se_cruza_con(self, otro):
        return (self.dia == otro.dia and minutos(self.inicio) < minutos(otro.fin)
                and minutos(otro.inicio) < minutos(self.fin))

    def contiene(self, otro):
        return (self.dia == otro.dia and minutos(self.inicio) <= minutos(otro.inicio)
                and minutos(otro.fin) <= minutos(self.fin))


def leer_franjas(texto):
    franjas = []
    for parte in texto.split(";"):
        if not parte.strip():
            continue
        datos = parte.strip().split()
        if len(datos) != 2:
            raise ValueError("Usa franjas como Lunes 08:00-12:00; Martes 14:00-18:00.")
        horas = datos[1].split("-")
        if len(horas) != 2:
            raise ValueError("Cada franja necesita hora inicial y final separadas por -.")
        franjas.append(BloqueHorario("FRANJA", datos[0], horas[0], horas[1]))
    return franjas


def disponible_en(franjas, bloque):
    for franja in franjas:
        if franja.contiene(bloque):
            return True
    return False
