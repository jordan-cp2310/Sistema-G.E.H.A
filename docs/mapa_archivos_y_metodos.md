# Mapa para localizar el código durante la exposición

| Qué mostrar | Archivo | Dónde mirar |
| --- | --- | --- |
| Construcción por inyección | `src/ensamblaje.py` | `crear_servicios` |
| Rol abstracto y subclases | `src/modelos/usuario.py` | `Usuario.permite`, `Administrador.permite`, `PlanificadorAcademico.permite` |
| Factory Method | `src/servicios/creacion_usuarios.py` | `CreadorUsuario.desde_registro`, creadores concretos y `crear` |
| Builder | `src/servicios/materia_builder.py` | `con_identidad`, `de_nivel`, `con_horas`, `construir` |
| Encapsulamiento, sobrecarga y Prototype | `src/modelos/materia.py` | `nombre`, `horas_semanales`, `cambiar_horas`, `duplicar` |
| Herencia de recursos | `src/modelos/aula.py`, `src/modelos/laboratorio.py` | `tiene_cupo`, `sirve_para_clase` |
| Validaciones y composición | `src/modelos/horario.py` | `agregar_clase`, `revisar_reglas`, `revisar_cruces`, `crear_revision` |
| Asignación, versiones y aprobación | `src/servicios/horarios.py` | `guardar_clase`, `crear_revision`, `registrar_aprobacion` |
| Carga y comparación | `src/servicios/revision_horarios.py` | `revisar_carga`, `comparar_versiones` |
| Strategy | `src/servicios/sugerencias.py` | `PrioridadSugerencia`, `ConservarDocente`, `ConservarBloque` |
| Adapter | `src/servicios/contratos.py`, `src/datos/exportacion_pdf.py` | `ExportadorHorario`, `ExportadorReportLab.exportar` |
| Contratos y sustitución de SQLite | `src/datos/contrato.py`, `tests/test_inyeccion.py` | `Repositorio`, `RepositorioMemoria` |
| Bitácora y respaldo | `src/datos/administracion.py` | `registrar`, `guardar_copia`, `recuperar_copia` |
| Interfaz visual por eventos | `src/interfaz/vista_asignaciones.py` | `guardar`, `abrir_sugerencias`, `cargar` |
