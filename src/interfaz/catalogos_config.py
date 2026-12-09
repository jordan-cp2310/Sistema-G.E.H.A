"""Configuración de formularios: nombres de campos, títulos y opciones."""
# Cada campo: (nombre interno, etiqueta, opciones fijas o catálogo de referencia).
CATALOGOS_UI = {
 "facultades": ("Facultades", (("codigo","Código",None),("nombre","Nombre",None)), ("codigo","nombre")),
 "materias": ("Materias", (("codigo","Código",None),("nombre","Nombre",None),("nivel","Nivel",None),("horas_teoria","Horas de teoría",None),("horas_practica","Horas de práctica",None)), ("codigo","nombre","nivel","horas_teoria","horas_practica")),
 "carreras": ("Carreras", (("codigo","Código",None),("nombre","Nombre",None),("facultad","Facultad","facultades"),("materias","Materias (códigos por comas)",None)), ("codigo","nombre","facultad","materias")),
 "periodos": ("Periodos", (("codigo","Código",None),("nombre","Nombre",None),("fecha_inicio","Inicio AAAA-MM-DD",None),("fecha_fin","Fin AAAA-MM-DD",None),("dias_clase","Días (Lunes, Martes...)",None),("jornadas","Jornadas (franjas)",None),("descansos","Descansos (franjas, opcional)",None)), ("codigo","nombre","fecha_inicio","fecha_fin","dias_clase")),
 "paralelos": ("Paralelos", (("codigo","Código",None),("nombre","Nombre",None),("nivel","Nivel",None),("jornada","Jornada",("mañana","tarde","noche")),("cantidad_estudiantes","Estudiantes",None),("carrera","Carrera","carreras"),("periodo","Periodo","periodos"),("materias","Materias (códigos por comas)",None),("extensiones","Extensiones autorizadas (franjas)",None)), ("codigo","nombre","nivel","jornada","cantidad_estudiantes","carrera","periodo","materias")),
 "profesores": ("Profesores", (("codigo","Código",None),("nombre","Nombre",None),("materias","Materias habilitadas (códigos)",None),("disponibilidad","Disponibilidad (franjas)",None),("horas_maximas","Máximo de horas semanales",None),("bloqueos","Descansos y bloqueos (franjas)",None)), ("codigo","nombre","materias","disponibilidad","horas_maximas")),
 "espacios": ("Aulas y laboratorios", (("codigo","Código",None),("nombre","Nombre",None),("tipo","Tipo",("aula","laboratorio")),("capacidad","Capacidad",None),("ubicacion","Ubicación",None),("equipos","Equipos (por comas)",None),("horas_bloqueadas","Bloqueos (franjas, opcional)",None),("tipo_laboratorio","Especialidad (solo laboratorio)",None),("puestos_disponibles","Puestos (aula: escribe 0)",None)), ("codigo","nombre","tipo","capacidad","ubicacion","equipos","puestos_disponibles")),
 "personal": ("Personal de apoyo", (("codigo","Código",None),("nombre","Nombre",None),("funcion","Función",None),("disponibilidad","Disponibilidad (franjas)",None),("horas_maximas","Máximo de horas semanales",None),("bloqueos","Descansos y bloqueos (franjas)",None)), ("codigo","nombre","funcion","disponibilidad","horas_maximas")),
 "bloques": ("Bloques horarios", (("codigo","Código",None),("dia","Día",("Lunes","Martes","Miércoles","Jueves","Viernes","Sábado","Domingo")),("inicio","Inicio HH:MM",None),("fin","Fin HH:MM",None)), ("codigo","dia","inicio","fin")),
}
CAMPOS_CLASE = (("codigo","Código de sesión",None),("materia","Materia","materias"),
 ("paralelo","Paralelo","paralelos"),("tipo","Tipo",("teoria","practica","tutoria")),
 ("necesita_laboratorio","Laboratorio (0 no / 1 sí)",("0","1")),
 ("equipos_necesarios","Equipos (por comas)",None),("profesor","Profesor","profesores"),
 ("aula","Espacio","espacios"),("bloque_horario","Bloque semanal","bloques"),
 ("personal_apoyo","Apoyo (opcional)",None))


def campos_con_opciones(campos, catalogos):
    resultado = []
    for nombre, etiqueta, opciones in campos:
        if type(opciones) is str:
            codigos = {}
            for fila in catalogos.listar(opciones):
                detalle = fila.get("nombre", "")
                if opciones == "bloques":
                    detalle = f"{fila['dia']} {fila['inicio']}–{fila['fin']}"
                codigos[fila["codigo"]] = f"{fila['codigo']} · {detalle}" if detalle else fila["codigo"]
            opciones = codigos
        resultado.append((nombre, etiqueta, opciones))
    return resultado
