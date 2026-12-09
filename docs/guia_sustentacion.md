# Guía de sustentación

## Guion sugerido de ocho minutos

| Tiempo | Qué mostrar | Idea para explicar |
| --- | --- | --- |
| 0:00–0:55 | Nombre, objetivo y UML acordado | «GEHA prepara horarios semanales a partir de la oferta y de los recursos disponibles. El planificador decide y el sistema valida». |
| 0:55–2:10 | `Horario`, `Clase`, `Usuario`, `Aula` | La composición relaciona horario y sesiones. La herencia permite representar roles y tipos de espacio. |
| 2:10–3:40 | `Materia`, `MateriaBuilder`, creadores, ensamblaje | Una propiedad controla el nombre. Factory Method, Builder y Prototype intervienen en operaciones de la aplicación. |
| 3:40–6:55 | Cruce, sugerencias, carga, revisión y PDF | Reproducir el flujo del ejemplo. Strategy ordena alternativas y Adapter genera el documento mediante el contrato. |
| 6:55–8:00 | Resultado, alcance y preguntas | La práctica y la tutoría cumplen las reglas. El histórico conserva la versión anterior. Exponer una dificultad real y su solución. |

El equipo puede repartir las secciones según el trabajo que realizó cada integrante. Antes de sustentar, ensayen el recorrido completo y preparen vestimenta semiformal según la rúbrica.

## Preguntas probables

**¿Dónde se ve la abstracción?** `Usuario` exige implementar `permite`. Las clases de horario representan solo datos y reglas necesarios para planificar la semana.

**¿Qué relación tienen Horario y Clase?** Composición. Las sesiones pertenecen a un horario y eliminar un borrador elimina sus sesiones. Una revisión obtiene copias independientes para que la aprobación previa siga intacta.

**¿Qué diferencia hay entre un atributo y una propiedad?** Una propiedad define cómo leer o modificar un valor. El nombre de Materia se valida mediante un setter y sus horas se modifican mediante `cambiar_horas`, que valida ambos valores antes de aplicarlos.

**¿Qué significa sobrecarga en este código?** `Materia.duplicar(codigo)` conserva el nombre y `Materia.duplicar(codigo, nombre)` acepta un nombre diferente. `@overload` describe las dos firmas para el análisis de tipos y Python ejecuta una sola implementación con un parámetro opcional.

**¿Dónde hay polimorfismo?** El horario invoca `sirve_para_clase` sobre un espacio. El laboratorio comprueba puestos y el aula aplica sus reglas. `Sesion` invoca `permite` sobre cualquiera de los dos roles. La aplicación también usa interfaces en forma de contratos abstractos para repositorios, sugerencias y exportación.

**¿Dónde se aplica inyección de dependencias?** `crear_servicios` entrega los repositorios, sesión y exportador al constructor de `ServicioHorarios`. `test_inyeccion.py` sustituye dependencias reales por objetos en memoria.

**¿Qué problemas resuelven Factory Method, Builder y Prototype?** Factory Method reconstruye el rol adecuado al iniciar sesión, Builder reúne y valida los datos al construir una materia y Prototype reutiliza un registro como base para otro código.

**¿Qué patrón estructural y de comportamiento se usan?** Adapter transforma los datos de consulta en un PDF mediante la interfaz del exportador. Strategy intercambia el orden de prioridad para conservar docente o bloque, reutilizando las mismas reglas.

**¿Dónde se ven los principios SOLID?** SRP separa reglas, pantallas, seguridad y persistencia. OCP permite añadir una estrategia de prioridad. LSP permite usar un laboratorio donde se espera un aula, respetando el contrato de aptitud. ISP mantiene un contrato de exportación de una sola operación y repositorios pequeños. DIP permite que el servicio reciba estas dependencias desde el ensamblaje.

**¿Por qué se usa una base local?** Es un piloto de escritorio para una computadora y un campus. SQLite persiste escenarios completos y permite respaldos. Las transacciones guardan cada modificación de manera consistente.

**¿Qué sucede si cambia la disponibilidad después de aprobar?** El horario vigente conserva las sesiones aprobadas. El planificador actualiza las condiciones operativas, crea una revisión y resuelve las incompatibilidades para aprobar una nueva versión.


## Demostración de facultades en v2.1

1. Entrar como `plan`: mostrar la cabecera FCT y el horario SW-3A. Explicar periodo, carrera, nivel, jornada, paralelo y cupo.
2. Provocar un cruce, seleccionar una sugerencia y observar que todavía no se guardó. Confirmar con Guardar clase.
3. Completar la práctica; revisar el porcentaje y añadir la tutoría. Aprobar y mostrar el calendario y el PDF filtrado.
4. Crear una revisión y explicar que se conservan las sesiones de la versión anterior.
5. Cerrar sesión y entrar como `plan_otra`: mostrar únicamente ECO-3A. El escenario es ficticio y comparte recursos para probar las restricciones.
6. Explicar que `coord` tiene alcance institucional. La ausencia de facultad en una cuenta debe ser una decisión del administrador.

**¿Por qué no basta con ocultar filas de la interfaz?** El servicio verifica el alcance antes de consultar, editar, eliminar, aprobar o exportar. Las pruebas intentan usar directamente un código externo y comprueban el rechazo.

**¿Qué pasa con un docente compartido?** Aunque cada facultad vea sus horarios, las reglas consideran las asignaciones de otras facultades del mismo periodo. También suman su carga semanal.

**¿Es inteligencia artificial?** No. Es asistencia basada en reglas y búsqueda de combinaciones válidas sobre recursos y bloques registrados. Strategy ordena las propuestas; la persona toma la decisión.

**¿Se garantizan los 10 puntos?** La implementación proporciona evidencias para la rúbrica. La calificación depende también de la exposición, del dominio individual, de las respuestas y de la vestimenta semiformal.

Entrega del informe indicada en la rúbrica: viernes 4 de diciembre de 2026, hasta las 17:00 (hora de Ecuador). Ensayar con la misma computadora y resolución que se usarán en clase.
