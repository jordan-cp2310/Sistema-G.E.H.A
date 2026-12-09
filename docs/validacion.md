# Verificación de GEHA v2.1

Verificación realizada el 29 de noviembre de 2026 en Windows con Python 3.14.0, Tkinter, SQLite y ReportLab 4.5.1. Se ejecutaron 37 pruebas automatizadas: las 29 originales y ocho nuevas de facultades. Resultado: OK, sin errores ni omisiones. No se volvió a ejecutar Linux/Python 3.12 en esta revisión.

```powershell
py -m unittest discover -s tests -v
```

La suite conserva la migración desde v1.2, los contratos en memoria, las dos pruebas de interfaz, la aprobación, las revisiones, el PDF filtrado y las copias. En Windows se corrigió el orden de limpieza del test de interfaz para cerrar SQLite antes de eliminar el directorio temporal.

Las pruebas nuevas comprueban catálogos y horarios por facultad; rechazo de códigos externos en consulta, diagnóstico, eliminación, aprobación y exportación; alcance local al crear; bloqueo de edición de catálogos externos; cruces de docente y espacio entre facultades; protección de recursos compartidos; y rechazo de sesiones con paralelo ajeno.

La inspección visual incluye tema claro, tema oscuro y ventana mínima de 970 × 660. Los formularios y el calendario ofrecen desplazamiento. Las capturas actualizadas están en `docs/capturas/`. La suite requiere una sesión gráfica para Tkinter.

Los datos usados son ficticios. La validación no constituye una certificación de rendimiento, concurrencia multiusuario ni cumplimiento de todos los reglamentos de una facultad real.
