"""Escenario adicional ficticio para demostrar alcance y recursos compartidos."""


def preparar_multifacultad(acceso, catalogos, horarios):
    acceso.iniciar_sesion("admin", "AdminGeha2026")
    acceso.crear_planificador("Coordinación institucional", "coord", "CoordGeha2026")
    acceso.crear_planificador("Planificación de otra facultad", "plan_otra", "OtraGeha2026")
    acceso.iniciar_sesion("coord", "CoordGeha2026")
    catalogos.guardar("facultades", {"codigo": "FCE", "nombre": "Facultad de ejemplo de Economía"})
    catalogos.guardar("carreras", {"codigo": "ECO", "nombre": "Economía de demostración", "facultad": "FCE", "materias": "POO"})
    catalogos.guardar("paralelos", {"codigo": "ECO3A", "nombre": "Economía tercero A", "nivel": 3, "jornada": "mañana",
                      "cantidad_estudiantes": 20, "carrera": "ECO", "periodo": "2026-2", "materias": "POO"})
    horarios.crear("ECO-3A", "Ejemplo de otra facultad", "2026-2", "ECO3A")
    # Mismo docente y aula que Software, en otro día: recursos institucionales.
    horarios.guardar_clase({"codigo": "ECO-T", "horario": "ECO-3A", "materia": "POO", "paralelo": "ECO3A",
                            "tipo": "teoria", "profesor": "DOC1", "aula": "A101", "bloque_horario": "MI08"})
    acceso.iniciar_sesion("admin", "AdminGeha2026")
    cuenta = next(f for f in acceso.listar_planificadores() if f["cuenta"] == "plan_otra")
    acceso.asignar_facultad(cuenta["codigo"], "FCE")
    acceso.cerrar_sesion()
