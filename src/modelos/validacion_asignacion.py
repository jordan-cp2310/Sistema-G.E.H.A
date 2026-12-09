from collections.abc import Callable
from dataclasses import dataclass


class CruceHorario(ValueError):
    def __init__(self, recurso, existente, propuesta):
        super().__init__(f"Cruce de {recurso} con la clase {existente.codigo}")
        self.recurso = recurso
        self.clase_en_conflicto = existente.codigo
        self.bloque = propuesta.bloque_horario


@dataclass(frozen=True)
class EslabonValidacion:
    regla: Callable
    siguiente: "EslabonValidacion | None" = None

    def validar(self, horario, propuesta, existentes):
        self.regla(horario, propuesta, existentes)
        if self.siguiente is not None:
            self.siguiente.validar(horario, propuesta, existentes)


def encadenar(*reglas):
    siguiente = None
    for regla in reversed(reglas):
        siguiente = EslabonValidacion(regla, siguiente)
    return siguiente


def validar_alcance(horario, propuesta, existentes):
    if not propuesta.esta_completa():
        raise ValueError("La clase necesita profesor, espacio y bloque horario.")
    if propuesta.paralelo.periodo.codigo != horario.periodo.codigo:
        raise ValueError("El paralelo y el horario deben pertenecer al mismo periodo.")
    if horario.paralelos and propuesta.paralelo.codigo not in horario.paralelos:
        raise ValueError("El paralelo está fuera del alcance de este horario.")
    if propuesta.materia.codigo not in propuesta.paralelo.materias:
        raise ValueError("La materia no está asignada a ese paralelo.")


def validar_docente(horario, propuesta, existentes):
    if not propuesta.profesor.puede_dar_materia(propuesta.materia.codigo):
        raise ValueError("El profesor no está habilitado para esa materia.")


def validar_jornada(horario, propuesta, existentes):
    bloque = propuesta.bloque_horario
    if not horario.periodo.permite_hora(bloque) or not propuesta.paralelo.permite_hora(bloque):
        raise ValueError("El bloque no respeta la jornada, días o descansos.")
    if not propuesta.profesor.esta_disponible(bloque):
        raise ValueError("El profesor no está disponible en ese bloque.")


def validar_espacio(horario, propuesta, existentes):
    # Polimorfismo: Aula y Laboratorio resuelven la misma operación.
    if not propuesta.aula.sirve_para_clase(propuesta):
        raise ValueError("El espacio no cumple cupo, laboratorio, equipos o bloqueos.")


def validar_carga(horario, propuesta, existentes):
    carga_profesor = propuesta.duracion
    carga_materia = propuesta.duracion
    for clase in existentes:
        if clase.profesor.codigo == propuesta.profesor.codigo:
            carga_profesor += clase.duracion
        if (clase.paralelo.codigo == propuesta.paralelo.codigo
                and clase.materia.codigo == propuesta.materia.codigo and clase.tipo == propuesta.tipo):
            carga_materia += clase.duracion
    if carga_profesor > propuesta.profesor.horas_maximas * 60:
        raise ValueError("La asignación supera la carga semanal del profesor.")
    horas = propuesta.materia.horas_teoria
    if propuesta.tipo == "practica":
        horas = propuesta.materia.horas_practica
    if propuesta.tipo != "tutoria" and carga_materia > horas * 60:
        raise ValueError("La asignación supera las horas de ese tipo para la materia y paralelo.")


def validar_apoyo(horario, propuesta, existentes):
    bloque = propuesta.bloque_horario
    for persona in propuesta.personal_apoyo:
        if not persona.esta_disponible(bloque):
            raise ValueError("El personal de apoyo no está disponible.")
        carga = propuesta.duracion
        for clase in existentes:
            for asignada in clase.personal_apoyo:
                if asignada.codigo == persona.codigo:
                    carga += clase.duracion
        if carga > persona.horas_maximas * 60:
            raise ValueError("La asignación supera la carga del personal de apoyo.")


def validar_cruces(horario, propuesta, existentes):
    for clase in existentes:
        if not clase.bloque_horario.se_cruza_con(propuesta.bloque_horario):
            continue
        if clase.paralelo.codigo == propuesta.paralelo.codigo:
            raise CruceHorario("paralelo", clase, propuesta)
        if clase.profesor.codigo == propuesta.profesor.codigo:
            raise CruceHorario("profesor", clase, propuesta)
        if clase.aula.codigo == propuesta.aula.codigo:
            raise CruceHorario("espacio", clase, propuesta)
        for persona in propuesta.personal_apoyo:
            for asignada in clase.personal_apoyo:
                if persona.codigo == asignada.codigo:
                    raise CruceHorario("personal de apoyo", clase, propuesta)

REGLAS = (validar_alcance, validar_docente, validar_jornada,
          validar_espacio, validar_carga, validar_apoyo)
CADENA_REGLAS = encadenar(*REGLAS)
CADENA_ASIGNACION = encadenar(*REGLAS, validar_cruces)
