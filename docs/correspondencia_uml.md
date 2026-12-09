# Correspondencia con el modelo acordado

Fuente principal: `diagramas/Modelo_General_Acordado.pdf` (10 páginas). El código conserva sus 15 clases del dominio.

| Clase del diagrama | Archivo | Responsabilidad aplicada |
| --- | --- | --- |
| Usuario | `usuario.py` | Clase abstracta y datos comunes. El método `permite` delega en el rol. |
| Administrador | `usuario.py` | Acceso a cuentas y configuración, permisos y copias. Las operaciones se coordinan en `ServicioAcceso`. |
| Planificador_Academico | `usuario.py` | Rol `PlanificadorAcademico`, asociado a Facultad por código y autorizado para planificación. |
| Facultad | `facultad.py` | Identifica la unidad que agrupa carreras. |
| Carrera | `carrera.py` | Mantiene facultad y materias de su oferta. |
| Materia | `materia.py` | Controla nombre, nivel y cargas teórica y práctica. Puede duplicarse. |
| Paralelo | `paralelo.py` | Corresponde a una carrera y un período y controla jornada, extensiones, cupo y oferta. |
| Profesor | `profesor.py` | Verifica materias habilitadas, disponibilidad, bloqueos y carga máxima. |
| Aula | `aula.py` | Evalúa cupo, equipos y bloqueos. |
| Laboratorio | `laboratorio.py` | Especializa Aula y comprueba puestos. |
| PersonalApoyo | `personal_apoyo.py` | Disponibilidad, bloqueos y carga para las sesiones que usan apoyo. |
| BloqueHorario | `bloque_horario.py` | Día, horas, duración y solapamiento. |
| Clase | `clase.py` | Sesión de teoría, práctica o tutoría. Recibe docente, espacio, bloque y apoyo. |
| Periodo | `periodo.py` | Fechas, días, jornadas y descansos. |
| Horario | `horario.py` | Composición de sesiones, reglas, cruces, protección y transiciones de versión. |

En la interfaz las acciones **Registrar aprobación**, **Crear revisión**, **Sugerir opciones** y **Exportar PDF** llaman a `ServicioHorarios`. El servicio materializa la operación, aplica las reglas del dominio y persiste o exporta mediante sus dependencias. La cobertura y la comparación se calculan en `revision_horarios.py`. La relación de composición entre Horario y Clase se mantiene al consultar y con la eliminación en cascada de las sesiones de un borrador.

`ServicioAcceso` autentica usando la política PBKDF2 y controla el ciclo de sesión. Las contraseñas protegidas permanecen en el almacenamiento de cuentas. Los distintos roles instancian sus clases mediante Factory Method. Las asociaciones guardadas por código se reconstruyen al usar los datos en planificación. Las capas técnicas complementan el modelo académico.
