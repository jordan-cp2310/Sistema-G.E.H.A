# Alcance operativo

GEHA prepara un patrón semanal representativo de un período en un campus. La base SQLite reside en la computadora de trabajo. Los días de clase y las franjas autorizadas controlan la semana, mientras las fechas identifican el período. El calendario se consulta por semanas tipo. Los cruces y cargas se comparan entre horarios del mismo período.

## Reglas académicas

- El mismo grupo, docente, espacio o personal de apoyo solo puede participar en una actividad a la vez. Las franjas contiguas se pueden usar juntas.
- El docente debe estar habilitado para la materia. La sesión completa debe caber en la disponibilidad y quedar fuera de cualquier descanso o bloqueo.
- La carga base se contabiliza en minutos por materia, paralelo y tipo. Las tutorías consumen tiempo del docente, del grupo, del espacio y del apoyo y se registran al completar la base del grupo.
- Las jornadas iniciales son 06:00–12:00, 12:00–18:00 y 18:00–23:59. Una extensión se registra expresamente en el paralelo y debe caber también en las franjas del período.
- Los espacios se validan por cupo, equipos y bloqueos. El laboratorio comprueba además sus puestos disponibles. El formulario permite exigir laboratorio y apoyo según la sesión.
- Las sugerencias usan los bloques registrados. Si se eligió un bloque, mantienen su duración. El botón de aplicación carga la opción en el formulario y el guardado vuelve a validar.
- Para aprobar se exige cobertura completa de los paralelos del horario y ausencia de conflictos. El alcance se congela en ese momento. Cada paralelo pertenece a una sola versión vigente por período.
- Los horarios aprobados e históricos se conservan con sus asignaciones y referencias de publicación. Pueden cambiar condiciones operativas de los recursos para preparar nuevos borradores. Las identidades de registros referenciados y la oferta utilizada quedan protegidas.

## Decisiones de implementación

En primera apertura, el administrador existe antes de que se registre la oferta. Puede asignar una facultad a cada planificador una vez que exista el catálogo. La adscripción limita las carreras, paralelos y horarios desde los servicios. Una cuenta sin facultad tiene alcance institucional y debe reservarse para coordinación. Materias, docentes, espacios, apoyo, periodos y bloques son compartidos. La validación consulta las sesiones de todas las facultades del mismo periodo para detectar cruces y carga máxima. Los recursos usados por horarios de otras facultades se modifican desde coordinación.

La aprobación registrada es un control interno del proyecto. La aprobación oficial, la publicación y el envío del horario siguen a cargo de la institución. La definición excluye calendarios individuales por fecha, matrícula, notas, expedientes, nómina, generación integral automática y conexiones con sistemas externos. La distribución del PDF se realiza por los canales institucionales.

El respaldo completo incluye datos, cuentas y bitácora. La restauración desde Administración acepta copias compatibles de GEHA v2.0 y v2.1, sustituye los datos locales y cierra la sesión. Una base de v1.2 se actualiza al abrirse. El archivo de la demostración se guarda con otro nombre.
