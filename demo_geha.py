"""Datos ficticios para la sustentación, en una base separada de la de trabajo."""


def preparar_demostracion(acceso, catalogos, horarios):
    acceso.configurar_administrador("Administración de demostración", "admin", "AdminGeha2026")
    acceso.iniciar_sesion("admin", "AdminGeha2026")
    acceso.crear_planificador("Planificación de demostración", "plan", "PlanGeha2026")
    acceso.cambiar_configuracion("Universidad Laica Eloy Alfaro de Manabí", "Manta · Datos de demostración")
    acceso.iniciar_sesion("plan", "PlanGeha2026")
    dias = "Lunes,Martes,Miércoles"
    jornada = "Lunes 08:00-12:00; Martes 08:00-12:00; Miércoles 08:00-12:00"
    datos = (
        ("facultades", {"codigo": "FCT", "nombre": "Ciencias de la Vida y Tecnologías"}),
        ("materias", {"codigo": "POO", "nombre": "Programación Orientada a Objetos", "nivel": 3,
                      "horas_teoria": 1, "horas_practica": 1}),
        ("carreras", {"codigo": "SW", "nombre": "Software", "facultad": "FCT", "materias": "POO"}),
        ("periodos", {"codigo": "2026-2", "nombre": "Periodo de demostración", "fecha_inicio": "2026-10-01",
                      "fecha_fin": "2027-02-19", "dias_clase": dias, "jornadas": jornada,
                      "descansos": "Lunes 10:00-10:30"}),
        ("paralelos", {"codigo": "3A", "nombre": "Tercero A", "nivel": 3, "jornada": "mañana",
                       "cantidad_estudiantes": 24, "carrera": "SW", "periodo": "2026-2", "materias": "POO"}),
        ("profesores", {"codigo": "DOC1", "nombre": "Docente de ejemplo", "materias": "POO",
                        "disponibilidad": jornada, "horas_maximas": 6}),
        ("espacios", {"codigo": "A101", "nombre": "Aula 101", "tipo": "aula", "capacidad": 32, "ubicacion": "Bloque A",
                      "equipos": "PROYECTOR", "horas_bloqueadas": "", "tipo_laboratorio": "", "puestos_disponibles": 0}),
        ("espacios", {"codigo": "LAB1", "nombre": "Laboratorio de software", "tipo": "laboratorio", "capacidad": 30,
                      "ubicacion": "Bloque B", "equipos": "PC,PROYECTOR", "horas_bloqueadas": "",
                      "tipo_laboratorio": "Informática", "puestos_disponibles": 28}),
        ("personal", {"codigo": "TEC1", "nombre": "Apoyo de laboratorio", "funcion": "Técnico",
                      "disponibilidad": jornada, "horas_maximas": 6}),
        ("bloques", {"codigo": "LU08", "dia": "Lunes", "inicio": "08:00", "fin": "09:00"}),
        ("bloques", {"codigo": "LU09", "dia": "Lunes", "inicio": "09:00", "fin": "10:00"}),
        ("bloques", {"codigo": "MA08", "dia": "Martes", "inicio": "08:00", "fin": "09:00"}),
        ("bloques", {"codigo": "MI08", "dia": "Miércoles", "inicio": "08:00", "fin": "09:00"}),
    )
    for tipo, fila in datos:
        catalogos.guardar(tipo, fila)
    horarios.crear("SW-3A", "Horario semanal de Software · Tercero A", "2026-2", "3A")
    horarios.guardar_clase({"codigo": "POO-T", "horario": "SW-3A", "materia": "POO", "paralelo": "3A",
                            "tipo": "teoria", "profesor": "DOC1", "aula": "A101", "bloque_horario": "LU08"})
    acceso.iniciar_sesion("admin", "AdminGeha2026")
    acceso.asignar_facultad(acceso.listar_planificadores()[0]["codigo"], "FCT")
    acceso.cerrar_sesion()
