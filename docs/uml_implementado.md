# Diagramas complementarios

Consulta el detalle completo de las 15 clases y sus multiplicidades en `diagramas/Modelo_General_Acordado.pdf`.

## Relaciones principales del dominio

```mermaid
classDiagram
direction TB
Usuario <|-- Administrador
Usuario <|-- PlanificadorAcademico
PlanificadorAcademico --> Facultad : trabaja en
Facultad "1" <-- "0..*" Carrera
Carrera "1" <-- "0..*" Paralelo
Carrera --> Materia : oferta
Paralelo --> Materia : cursa
Periodo "1" <-- "0..*" Paralelo
Horario --> Periodo
Horario --> Paralelo : organiza
Horario "1" *-- "0..*" Clase
Clase --> Materia
Clase --> Paralelo
Clase --> Profesor
Clase --> Aula
Clase --> BloqueHorario
Clase --> PersonalApoyo
Aula <|-- Laboratorio
```

## Ciclo de una versión

```mermaid
stateDiagram-v2
    Borrador --> Aprobada: Carga completa y sin conflictos
    Aprobada --> Historica: Se aprueba la revisión
    Borrador --> Eliminada: El planificador elimina el borrador
```

Crear una revisión copia las sesiones en otro horario con estado Borrador y la versión siguiente. La versión aprobada anterior sigue vigente hasta que se aprueba la revisión.

## Servicios y dependencias

```mermaid
flowchart TD
    Arranque[Ensamblaje] --> Vistas[Interfaz Tkinter]
    Arranque --> Servicios[Servicios]
    Vistas --> Servicios
    Servicios --> Dominio[Clases del dominio]
    Servicios --> Contratos[Contratos de salida]
    Repositorios[Repositorios SQLite] -. implementan .-> Contratos
    PDF[Adaptador ReportLab] -. implementa .-> Contratos
```


## Alcance incorporado en v2.1

`AmbitoFacultad` es un servicio de autorización, no una nueva entidad del UML de dominio. Conserva las 15 clases acordadas. Usa Facultad → Carrera → Paralelo para determinar pertenencia y examina el alcance y las sesiones del horario. Las 15 entidades no representan el número total de clases auxiliares de la aplicación.

```mermaid
flowchart LR
    Sesion --> AmbitoFacultad
    ServicioCatalogos --> AmbitoFacultad
    ServicioHorarios --> ServicioCatalogos
    AmbitoFacultad --> Repositorios
    ServicioHorarios --> ValidacionGlobal[Validación de recursos de todas las facultades]
```
