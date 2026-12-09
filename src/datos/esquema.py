"""Nombres y columnas fijos. Nunca se obtienen de texto SQL del usuario."""
CAMPOS = {
    "materias": ("codigo", "nombre", "nivel", "horas_teoria", "horas_practica"),
    "facultades": ("codigo", "nombre"),
    "carreras": ("codigo", "nombre", "facultad", "materias"),
    "periodos": ("codigo", "nombre", "fecha_inicio", "fecha_fin", "dias_clase", "jornadas", "descansos"),
    "paralelos": ("codigo", "nombre", "nivel", "jornada", "cantidad_estudiantes", "carrera", "periodo", "materias", "extensiones"),
    "profesores": ("codigo", "nombre", "materias", "disponibilidad", "horas_maximas", "bloqueos"),
    "espacios": ("codigo", "nombre", "tipo", "capacidad", "ubicacion", "equipos", "horas_bloqueadas", "tipo_laboratorio", "puestos_disponibles"),
    "personal": ("codigo", "nombre", "funcion", "disponibilidad", "horas_maximas", "bloqueos"),
    "bloques": ("codigo", "dia", "inicio", "fin"),
    "horarios": ("codigo", "nombre", "periodo", "responsable", "version", "estado", "raiz", "origen", "paralelos", "aprobado_por", "fecha_aprobacion"),
    "clases": ("codigo", "horario", "materia", "paralelo", "tipo", "necesita_laboratorio", "equipos_necesarios", "profesor", "aula", "bloque_horario", "personal_apoyo", "referencia"),
}

SQL = """
CREATE TABLE IF NOT EXISTS usuarios (
 codigo INTEGER PRIMARY KEY, nombre TEXT NOT NULL,
 cuenta TEXT NOT NULL UNIQUE COLLATE NOCASE, clave_protegida TEXT NOT NULL,
 rol TEXT NOT NULL CHECK(rol IN ('administrador','planificador')),
 activo INTEGER NOT NULL DEFAULT 1 CHECK(activo IN (0,1)),
 puede_aprobar INTEGER NOT NULL DEFAULT 1, puede_exportar INTEGER NOT NULL DEFAULT 1,
 facultad TEXT REFERENCES facultades(codigo)
);
CREATE TABLE IF NOT EXISTS materias (
 codigo TEXT PRIMARY KEY COLLATE NOCASE, nombre TEXT NOT NULL,
 nivel INTEGER NOT NULL CHECK(nivel>0), horas_teoria INTEGER NOT NULL CHECK(horas_teoria>=0),
 horas_practica INTEGER NOT NULL CHECK(horas_practica>=0), CHECK(horas_teoria+horas_practica>0)
);
CREATE TABLE IF NOT EXISTS facultades (codigo TEXT PRIMARY KEY, nombre TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS carreras (
 codigo TEXT PRIMARY KEY, nombre TEXT NOT NULL, facultad TEXT NOT NULL REFERENCES facultades(codigo),
 materias TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS periodos (
 codigo TEXT PRIMARY KEY, nombre TEXT NOT NULL, fecha_inicio TEXT NOT NULL,
 fecha_fin TEXT NOT NULL, dias_clase TEXT NOT NULL, jornadas TEXT NOT NULL, descansos TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS paralelos (
 codigo TEXT PRIMARY KEY, nombre TEXT NOT NULL, nivel INTEGER NOT NULL CHECK(nivel>0),
 jornada TEXT NOT NULL, cantidad_estudiantes INTEGER NOT NULL CHECK(cantidad_estudiantes>0),
 carrera TEXT NOT NULL REFERENCES carreras(codigo), periodo TEXT NOT NULL REFERENCES periodos(codigo),
 materias TEXT NOT NULL, extensiones TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS profesores (
 codigo TEXT PRIMARY KEY, nombre TEXT NOT NULL, materias TEXT NOT NULL,
 disponibilidad TEXT NOT NULL, horas_maximas INTEGER NOT NULL CHECK(horas_maximas>0), bloqueos TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS espacios (
 codigo TEXT PRIMARY KEY, nombre TEXT NOT NULL, tipo TEXT NOT NULL CHECK(tipo IN ('aula','laboratorio')),
 capacidad INTEGER NOT NULL CHECK(capacidad>0), ubicacion TEXT NOT NULL, equipos TEXT NOT NULL,
 horas_bloqueadas TEXT NOT NULL, tipo_laboratorio TEXT NOT NULL, puestos_disponibles INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS personal (
 codigo TEXT PRIMARY KEY, nombre TEXT NOT NULL, funcion TEXT NOT NULL,
 disponibilidad TEXT NOT NULL, horas_maximas INTEGER NOT NULL CHECK(horas_maximas>0), bloqueos TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS bloques (
 codigo TEXT PRIMARY KEY, dia TEXT NOT NULL, inicio TEXT NOT NULL, fin TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS configuracion (
 clave TEXT PRIMARY KEY, valor TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS bitacora (
 id INTEGER PRIMARY KEY, fecha TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 usuario INTEGER REFERENCES usuarios(codigo), accion TEXT NOT NULL, detalle TEXT NOT NULL
);
"""
TABLAS_HORARIOS = """CREATE TABLE IF NOT EXISTS horarios (
 codigo TEXT PRIMARY KEY, nombre TEXT NOT NULL, periodo TEXT NOT NULL REFERENCES periodos(codigo),
 responsable INTEGER NOT NULL REFERENCES usuarios(codigo), version INTEGER NOT NULL DEFAULT 1,
 estado TEXT NOT NULL DEFAULT 'borrador' CHECK(estado IN ('borrador','aprobado','histórico')),
 raiz TEXT NOT NULL, origen TEXT NOT NULL DEFAULT '', paralelos TEXT NOT NULL DEFAULT '',
 aprobado_por INTEGER REFERENCES usuarios(codigo), fecha_aprobacion TEXT NOT NULL DEFAULT '',
 UNIQUE(raiz,version)
);
CREATE TABLE IF NOT EXISTS clases (
 codigo TEXT PRIMARY KEY, horario TEXT NOT NULL REFERENCES horarios(codigo) ON DELETE CASCADE,
 materia TEXT NOT NULL REFERENCES materias(codigo), paralelo TEXT NOT NULL REFERENCES paralelos(codigo),
 tipo TEXT NOT NULL CHECK(tipo IN ('teoria','practica','tutoria')), necesita_laboratorio INTEGER NOT NULL CHECK(necesita_laboratorio IN (0,1)),
 equipos_necesarios TEXT NOT NULL, profesor TEXT NOT NULL REFERENCES profesores(codigo),
 aula TEXT NOT NULL REFERENCES espacios(codigo), bloque_horario TEXT NOT NULL REFERENCES bloques(codigo),
 personal_apoyo TEXT NOT NULL, referencia TEXT NOT NULL
);
"""
INDICES = """
CREATE INDEX IF NOT EXISTS clases_por_horario ON clases(horario);
CREATE UNIQUE INDEX IF NOT EXISTS horario_borrador ON horarios(raiz) WHERE estado='borrador';
CREATE UNIQUE INDEX IF NOT EXISTS horario_aprobado ON horarios(raiz) WHERE estado='aprobado';
"""
