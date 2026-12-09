# Novedades de GEHA v2.2

Al guardar una sesión con un cruce, GEHA abre un panel con el conflicto, el bloque
y las alternativas válidas. Aplicar una alternativa actualiza el formulario.
Guardar vuelve a validar y confirma la sesión.

| Patrón | Dónde se aplica |
|---|---|
| Observer | Una aprobación o un paso a histórico publica CambioHorario. Los observadores registran avisos para administración, coordinación y planificadores con alcance al horario. Se consultan desde Notificaciones. |
| Cadena de responsabilidad | Alcance, docente, jornada, espacio, carga y apoyo se validan sucesivamente. Si un eslabón falla, detiene la asignación. La validación de cruces conserva el detalle del recurso y la sesión conflictiva. |
| Strategy | Conservar docente, conservar bloque y elegir el primer bloque disponible cambian el orden de las propuestas válidas de una sesión. El encargado toma la decisión y construye el horario por sesiones. |

Para reproducir el choque en una demo nueva, entra con `plan` y abre
**Horarios → Asignaciones**. Selecciona `SW-3A` y crea una sesión `POO-P` con
materia `POO`, paralelo `3A`, tipo práctica, docente `DOC1`, espacio `LAB1`
y bloque `LU08`. Guarda para ver el cruce con `POO-T`.
Selecciona una alternativa y pulsa **Aplicar a formulario**. El siguiente guardado
confirma la sesión.

La publicación corresponde a la aprobación interna existente. Las notificaciones
se guardan en SQLite dentro de la misma transacción. La bandeja no envía correo.
El informe y el UML incluidos corresponden a la entrega académica v2.1.

# G.E.H.A. v2.1

Gestión y Elaboración de Horarios Académicos. Aplicación de escritorio para planificar una semana académica en un campus. El planificador elige las sesiones. GEHA valida las asignaciones y ofrece alternativas entre los recursos registrados.

## Abrir en Windows

Descomprime el ZIP completo y abre una terminal en la carpeta que contiene `main.py`. Necesitas Python 3.10 o superior con Tkinter. ReportLab se usa para exportar PDF.

```powershell
py -m pip install -r requirements.txt
py main.py
```

Si tu instalación utiliza el comando `python`, sustituye `py` por `python`. En Linux suele utilizarse `python3` y Tkinter puede requerir el paquete correspondiente a tu distribución.

En la primera apertura crea el administrador. Luego inicia sesión, crea una cuenta de planificador y accede con ella. Cuando ya exista una facultad, el administrador puede vincular el planificador desde **Cuentas → Asignar facultad**. La base de trabajo se guarda en `data/geha.db`.

## Demostración

```powershell
py main.py --demo
```

| Rol | Cuenta | Contraseña de demostración |
| --- | --- | --- |
| Planificador | `plan` | `PlanGeha2026` |
| Otra facultad | `plan_otra` | `OtraGeha2026` |
| Coordinación institucional | `coord` | `CoordGeha2026` |
| Administrador | `admin` | `AdminGeha2026` |

La demostración usa `data/geha_demo.db` y se inicializa al abrirla por primera vez. Incluye un borrador con la teoría de POO ubicada y una hora práctica pendiente. El recorrido de exposición está en [Demostración](docs/demostracion.md).

## Mejoras de la versión 2.1

- Panel con paralelos, borradores, horas pendientes y versiones aprobadas.
- Contexto de facultad visible y navegación con sección activa.
- Asignaciones con formulario y sesiones en paneles separados; los botones permanecen visibles al desplazar el formulario.
- Selectores con código y nombre; materias según paralelo y docentes según materia.
- Sugerencias con explicación de los recursos que conservan. Aplicar rellena el formulario; Guardar confirma.
- Revisión con porcentaje de cobertura y calendario gráfico con carriles para sesiones simultáneas.
- Filtros plegables para dar más espacio al calendario. Consulta tabular disponible como alternativa.
- Alcance comprobado en los servicios, incluso si se intenta utilizar directamente el código de otra facultad.

### Facultades y recursos institucionales

Cada planificador adscrito consulta y modifica carreras, paralelos y horarios de su facultad. Los recursos, materias, periodos y bloques son catálogos institucionales compartidos. Las colisiones y cargas se validan entre facultades del mismo periodo. Si un recurso ya se usa en un horario de otra facultad, su edición se reserva a coordinación institucional.

Una cuenta de planificador **sin facultad asignada tiene alcance institucional**. Se conserva para configurar el piloto y coordinar recursos comunes; el administrador debe asignar facultad a las cuentas operativas. Esto se muestra como «Coordinación institucional» en la cabecera. No es una aplicación multiempresa ni un servicio web concurrente.

La segunda facultad de `--demo` es ficticia y comparte POO, el docente y el aula para evidenciar los cruces. No representa una malla oficial. Se carga únicamente en una base de demostración nueva; una base existente se conserva.

## Flujo de trabajo

| Área | Qué puedes hacer |
| --- | --- |
| Oferta académica | Registrar facultad, carrera, período, materia, nivel y paralelo. Separar teoría y práctica. Estimar paralelos a partir de la demanda. |
| Recursos | Trabajar con docentes habilitados, aulas, laboratorios, apoyo, capacidad, equipos, bloques, descansos y disponibilidad. |
| Asignaciones | Crear un borrador, asignar o mover sesiones, validar cruces y escoger una alternativa. |
| Tutorías y cambios | Añadir tutorías después de completar la carga base del grupo y editar una revisión del horario aprobado. |
| Consulta | Revisar carga, conflictos, recursos y cambios. Consultar el calendario, filtrar, registrar una aprobación interna y exportar PDF. |
| Administración | Manejar cuentas, permisos de aprobación y exportación, facultades asociadas, cambios de clave, cabecera institucional, bitácora y copias. |

Registra facultad y materias antes de la carrera y el paralelo. Crea el período antes de sus paralelos y horarios. Registra profesores, espacios y bloques antes de asignar. Usa fechas `AAAA-MM-DD`, franjas como `Lunes 08:00-12:00; Martes 14:00-18:00` y listas como `POO,BD` o `PC,PROYECTOR`.

Al crear un horario, escribe los códigos de los paralelos que desea abarcar o deja el campo vacío para cubrir la oferta del período de tu facultad. En cuentas adscritas, ese alcance se fija al crear el borrador. La aprobación registra un alcance fijo. Para editar una versión aprobada selecciona **Crear revisión**. Al aprobar la revisión, la versión anterior queda en el historial.

La aplicación abre las bases válidas de GEHA v1.2 y actualiza su esquema al iniciar. Para usar una base anterior, conserva una copia y coloca una copia de `geha.db` en la carpeta `data` del proyecto extraído antes del primer inicio.

## Código y sustentación

- [Correspondencia con el UML acordado](docs/correspondencia_uml.md)
- [Diagramas complementarios de la implementación](docs/uml_implementado.md)
- [Mapa de clases, métodos y patrones](docs/mapa_archivos_y_metodos.md)
- [Guía de sustentación y preguntas](docs/guia_sustentacion.md)
- [Alcance operativo](docs/alcance_y_limites.md)
- [Verificación de la entrega](docs/validacion.md)
- UML original del equipo en `diagramas/Modelo_General_Acordado.pdf`.

```powershell
py demo_poo.py
py -m unittest discover -s tests -v
```

Las pruebas trabajan con directorios temporales. Las pruebas de Tkinter requieren una sesión gráfica.
