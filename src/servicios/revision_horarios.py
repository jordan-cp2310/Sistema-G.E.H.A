"""Carga y comparación del horario semanal."""
from collections import Counter

from src.modelos.bloque_horario import DIAS, minutos

TIPOS_CARGA = ("teoria", "practica")
FILTROS = ("facultad", "carrera", "nivel", "jornada", "paralelo", "profesor", "aula")
CAMPOS_CAMBIO = ("materia", "paralelo", "tipo", "profesor", "aula", "bloque_horario",
                 "personal_apoyo", "necesita_laboratorio", "equipos_necesarios")


def orden_semanal(fila):
    return DIAS.index(fila["dia"]), minutos(fila["inicio"]), minutos(fila["fin"]), fila["codigo"]


def revisar_carga(paralelos, materias, clases):
    asignados = Counter()
    profesores = Counter()
    espacios = Counter()
    for clase in clases:
        asignados[clase.paralelo.codigo, clase.materia.codigo, clase.tipo] += clase.duracion
        profesores[clase.profesor.codigo] += clase.duracion
        espacios[clase.aula.codigo] += clase.duracion
    pendientes = []
    previsto = 0
    for paralelo in paralelos:
        for codigo in paralelo.materias:
            materia = materias[codigo]
            for tipo in TIPOS_CARGA:
                meta = getattr(materia, "horas_" + tipo) * 60
                falta = meta - asignados[paralelo.codigo, codigo, tipo]
                previsto += meta
                if falta > 0:
                    pendientes.append({"paralelo": paralelo.codigo, "materia": codigo, "tipo": tipo,
                                       "previstos": meta, "pendientes": falta})
    return {"pendientes": pendientes, "previstos": previsto,
            "ubicados": previsto - sum(fila["pendientes"] for fila in pendientes),
            "profesores": dict(profesores), "espacios": dict(espacios)}


def comparar_versiones(base, actual):
    antes = {fila["referencia"]: fila for fila in base}
    ahora = {fila["referencia"]: fila for fila in actual}
    cambios = []
    for referencia in sorted(antes.keys() | ahora.keys()):
        previo = antes.get(referencia)
        nuevo = ahora.get(referencia)
        if previo is None:
            cambios.append((referencia, "Añadida", ""))
        elif nuevo is None:
            cambios.append((referencia, "Eliminada", ""))
        else:
            detalle = []
            for campo in CAMPOS_CAMBIO:
                if previo[campo] != nuevo[campo]:
                    detalle.append(f"{campo}: {previo[campo]} → {nuevo[campo]}")
            if detalle:
                cambios.append((referencia, "Modificada", "; ".join(detalle)))
    return cambios
