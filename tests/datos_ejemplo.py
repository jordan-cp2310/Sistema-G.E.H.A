"""Datos ficticios, usados únicamente en bases temporales de prueba."""


def preparar(acceso,catalogos,horarios):
    acceso.configurar_administrador("Admin de prueba","admin","ClavePrueba123")
    acceso.iniciar_sesion("admin","ClavePrueba123")
    acceso.crear_planificador("Plan de prueba","plan","ClavePrueba456")
    acceso.iniciar_sesion("plan","ClavePrueba456")
    datos = [
        ("facultades",{"codigo":"F","nombre":"Tecnologías"}),
        ("materias",{"codigo":"POO","nombre":"Programación Orientada a Objetos","nivel":3,"horas_teoria":4,"horas_practica":4}),
        ("materias",{"codigo":"BD","nombre":"Bases de datos","nivel":3,"horas_teoria":4,"horas_practica":2}),
        ("carreras",{"codigo":"SOFT","nombre":"Software","facultad":"F","materias":"POO,BD"}),
        ("periodos",{"codigo":"P","nombre":"Periodo de prueba","fecha_inicio":"2026-10-01","fecha_fin":"2027-02-01","dias_clase":"Lunes,Martes","jornadas":"Lunes 08:00-12:00; Martes 08:00-12:00","descansos":"Lunes 10:00-10:30"}),
        ("paralelos",{"codigo":"A","nombre":"Tercero A","nivel":3,"jornada":"mañana","cantidad_estudiantes":20,"carrera":"SOFT","periodo":"P","materias":"POO,BD"}),
        ("paralelos",{"codigo":"B","nombre":"Tercero B","nivel":3,"jornada":"mañana","cantidad_estudiantes":20,"carrera":"SOFT","periodo":"P","materias":"POO,BD"}),
        ("profesores",{"codigo":"PRO1","nombre":"Docente uno","materias":"POO,BD","disponibilidad":"Lunes 08:00-12:00; Martes 08:00-12:00","horas_maximas":4}),
        ("profesores",{"codigo":"PRO2","nombre":"Docente dos","materias":"POO,BD","disponibilidad":"Lunes 08:00-12:00; Martes 08:00-12:00","horas_maximas":8}),
        ("espacios",{"codigo":"AU","nombre":"Aula 1","tipo":"aula","capacidad":30,"ubicacion":"Edificio A","equipos":"PROYECTOR","horas_bloqueadas":"","tipo_laboratorio":"","puestos_disponibles":0}),
        ("espacios",{"codigo":"LAB","nombre":"Laboratorio 1","tipo":"laboratorio","capacidad":30,"ubicacion":"Edificio B","equipos":"PROYECTOR,PC","horas_bloqueadas":"","tipo_laboratorio":"Informática","puestos_disponibles":25}),
        ("personal",{"codigo":"AP","nombre":"Apoyo uno","funcion":"Técnico","disponibilidad":"Lunes 08:00-12:00; Martes 08:00-12:00","horas_maximas":4}),
        ("bloques",{"codigo":"B1","dia":"Lunes","inicio":"08:00","fin":"09:00"}),
        ("bloques",{"codigo":"B2","dia":"Lunes","inicio":"09:00","fin":"10:00"}),
        ("bloques",{"codigo":"B3","dia":"Lunes","inicio":"08:30","fin":"09:30"}),
        ("bloques",{"codigo":"B4","dia":"Martes","inicio":"08:00","fin":"11:00"}),
        ("bloques",{"codigo":"DESC","dia":"Lunes","inicio":"10:00","fin":"11:00"}),
    ]
    for tipo,fila in datos:
        catalogos.guardar(tipo,fila)
    horarios.crear("H","Horario A","P")
    horarios.crear("H2","Horario B","P")


def clase(codigo="C1",horario="H",materia="POO",paralelo="A",profesor="PRO1",aula="AU",bloque="B1",apoyo="",laboratorio=0,tipo="teoria",equipos=""):
    return {"codigo":codigo,"horario":horario,"materia":materia,"paralelo":paralelo,
            "profesor":profesor,"aula":aula,"bloque_horario":bloque,"personal_apoyo":apoyo,
            "necesita_laboratorio":laboratorio,"tipo":tipo,"equipos_necesarios":equipos}
