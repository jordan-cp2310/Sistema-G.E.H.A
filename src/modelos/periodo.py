from src.modelos.validaciones import codigo_valido, texto_obligatorio, revisar_fechas
from src.modelos.bloque_horario import DIAS, disponible_en


class Periodo:
    def __init__(self, codigo, nombre, fecha_inicio, fecha_fin, dias_clase, jornadas, descansos):
        self.codigo = codigo_valido(codigo)
        self.nombre = texto_obligatorio(nombre, "Nombre de periodo")
        self.cambiar_fechas(fecha_inicio, fecha_fin)
        if not dias_clase or not jornadas:
            raise ValueError("El periodo necesita días de clase y jornadas permitidas.")
        for dia in dias_clase:
            if dia not in DIAS:
                raise ValueError("Los días del periodo deben escribirse con sus tildes.")
        self.dias_clase = dias_clase
        self.jornadas = jornadas
        self.descansos = descansos

    def cambiar_fechas(self, inicio, fin):
        revisar_fechas(inicio, fin)
        self.fecha_inicio = inicio
        self.fecha_fin = fin

    def cambiar_jornadas(self, jornadas):
        if not jornadas:
            raise ValueError("Define al menos una jornada.")
        self.jornadas = jornadas

    def agregar_descanso(self, bloque):
        self.descansos.append(bloque)

    def permite_hora(self, bloque):
        if bloque.dia not in self.dias_clase or not disponible_en(self.jornadas, bloque):
            return False
        for descanso in self.descansos:
            if descanso.se_cruza_con(bloque):
                return False
        return True
