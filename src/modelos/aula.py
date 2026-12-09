from src.modelos.validaciones import codigo_valido, texto_obligatorio, entero_positivo


class Aula:
    tipo = "aula"

    def __init__(self, codigo, nombre, capacidad, ubicacion, equipos, horas_bloqueadas):
        self.codigo = codigo_valido(codigo)
        self.nombre = texto_obligatorio(nombre, "Nombre de espacio")
        self.capacidad = entero_positivo(capacidad, "Capacidad")
        self.ubicacion = texto_obligatorio(ubicacion, "Ubicación")
        self.equipos = equipos
        self.horas_bloqueadas = horas_bloqueadas

    def cambiar_capacidad(self, capacidad):
        self.capacidad = entero_positivo(capacidad, "Capacidad")

    def bloquear_hora(self, bloque):
        self.horas_bloqueadas.append(bloque)

    def tiene_cupo(self, cantidad):
        return cantidad <= self.capacidad

    def sirve_para_clase(self, clase):
        if clase.necesita_laboratorio or not self.tiene_cupo(clase.paralelo.cantidad_estudiantes):
            return False
        return self._cumple_recursos(clase)

    def _cumple_recursos(self, clase):
        for equipo in clase.equipos_necesarios:
            if equipo not in self.equipos:
                return False
        for bloqueo in self.horas_bloqueadas:
            if bloqueo.se_cruza_con(clase.bloque_horario):
                return False
        return True
