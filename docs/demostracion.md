# Demostración de principio a fin

1. Ejecutar `py main.py --demo` e iniciar como `plan` con `PlanGeha2026`. En **Horarios → Revisar carga**, elegir `SW-3A`. Debe faltar una hora práctica de POO.
2. Abrir **Asignaciones y tutorías**. Crear la sesión `POO-P` de `POO`, paralelo `3A`, tipo `practica`, requiere laboratorio `1`, equipo `PC`, docente `DOC1`, espacio `LAB1`, bloque `LU08` y apoyo `TEC1`. Al pulsar **Guardar clase** debe indicar el cruce con la teoría.
3. Pulsar **Sugerir opciones**, elegir la primera alternativa y **Aplicar a formulario**. La alternativa conserva docente y laboratorio y usa `LU09`. Pulsar **Guardar clase** para confirmar.
4. Crear `POO-TUT`, con `POO`, `3A`, tipo `tutoria`, laboratorio `0`, docente `DOC1`, espacio `A101` y bloque `MA08`. Los equipos y el apoyo pueden quedar vacíos. Guardar y revisar carga. La base mostrará 120 de 120 minutos. El docente tendrá 180 minutos contando tutoría.
5. En **Horarios y versiones**, seleccionar `SW-3A` y pulsar **Registrar aprobación**. Ir a **Consultar y exportar**, filtrar por espacio `LAB1` y aplicar el filtro. Abrir **Calendario semanal**. Exportar el PDF y verificar que solo aparezca la práctica.
6. Regresar a **Horarios y versiones**, elegir `SW-3A` y pulsar **Crear revisión**. Escribir `SW-3A-R2`. En **Asignaciones y tutorías**, seleccionar la práctica de la revisión, cambiar su bloque a `MI08` y guardar. En **Revisar carga → Cambios de versión**, ver el cambio `LU09 → MI08`. Consultar el original para comprobar la hora anterior.
7. Aprobar `SW-3A-R2`. La versión 1 queda histórica y la 2 vigente. Si se dispone de tiempo, cerrar sesión y entrar como `admin` con `AdminGeha2026`. En **Administración**, abrir la bitácora o guardar un respaldo en una ruta propia.

Para repetir la exposición desde cero, conserva o mueve `data/geha_demo.db` con la aplicación cerrada. Al volver a iniciar con `--demo` se creará un ejemplo nuevo.
