"""Gestiona catálogos. Recibe todos los repositorios y la sesión por constructor."""
from contextlib import nullcontext
from src.servicios.ambito_facultad import AmbitoFacultad

from src.modelos.validaciones import codigo_valido, entero_positivo, lista_textos

CATALOGOS = ("facultades", "materias", "carreras", "periodos", "paralelos",
             "profesores", "espacios", "personal", "bloques")

# Referencias guardadas como códigos o listas de códigos separadas por comas.
REFERENCIAS = {
    "facultades": (("carreras", "facultad"),),
    "materias": (("carreras", "materias"), ("paralelos", "materias"), ("profesores", "materias"), ("clases", "materia")),
    "carreras": (("paralelos", "carrera"),),
    "periodos": (("paralelos", "periodo"), ("horarios", "periodo")),
    "paralelos": (("clases", "paralelo"), ("horarios", "paralelos")),
    "profesores": (("clases", "profesor"),),
    "espacios": (("clases", "aula"),),
    "personal": (("clases", "personal_apoyo"),),
    "bloques": (("clases", "bloque_horario"),),
}


CAMPOS_OPERATIVOS = {
    "profesores": ("disponibilidad", "horas_maximas", "bloqueos"),
    "personal": ("disponibilidad", "horas_maximas", "bloqueos"),
    "espacios": ("capacidad", "equipos", "horas_bloqueadas", "puestos_disponibles"),
    "paralelos": ("cantidad_estudiantes", "extensiones"),
    "periodos": ("dias_clase", "jornadas", "descansos"),
}


class ServicioCatalogos:
    def __init__(self, repositorios, constructor, sesion, transaccion=nullcontext, administracion=None):
        self.repositorios = repositorios
        self.constructor = constructor
        self.sesion = sesion
        self.transaccion = transaccion
        self.administracion = administracion
        self.ambito = AmbitoFacultad(repositorios, sesion)

    def listar(self, tipo):
        self.sesion.exigir("materias")
        if tipo not in CATALOGOS:
            raise ValueError("Catálogo no permitido.")
        return [fila for fila in self.repositorios[tipo].listar() if self.ambito.permite(tipo, fila)]

    def obtener_objeto(self, tipo, codigo):
        self.sesion.exigir("materias")
        self.ambito.exigir(tipo, self.repositorios[tipo].obtener(codigo_valido(codigo)))
        return self.constructor.obtener(tipo, codigo)

    def _exigir_libre(self, tipo, codigo):
        for tabla, campo in REFERENCIAS[tipo]:
            for fila in self.repositorios[tabla].listar():
                if codigo in lista_textos(str(fila[campo])):
                    raise ValueError("El registro se utiliza en " + tabla + ". Las referencias protegen su identidad y la oferta aprobada.")

    def guardar(self, tipo, datos, codigo_anterior=None):
        with self.transaccion():
            objeto = self._guardar(tipo, datos, codigo_anterior)
            self._auditar("Editar catálogo" if codigo_anterior else "Crear registro", tipo, objeto.codigo)
            return objeto

    def _guardar(self, tipo, datos, codigo_anterior):
        self.sesion.exigir("materias")
        if tipo not in CATALOGOS:
            raise ValueError("Catálogo no permitido.")
        d = dict(datos)
        d["codigo"] = codigo_valido(d["codigo"])
        for campo in d:
            if type(d[campo]) is str:
                d[campo] = d[campo].strip()
        for campo in ("facultad", "carrera", "periodo"):
            if campo in d:
                d[campo] = codigo_valido(d[campo])
        if "materias" in d:
            d["materias"] = ",".join(self.constructor.materias(d["materias"]))
        if "equipos" in d:
            d["equipos"] = ",".join(lista_textos(d["equipos"]))
        if tipo == "espacios":
            d["tipo"] = d["tipo"].lower()
            d["puestos_disponibles"] = self.constructor.numero(d, "puestos_disponibles")
        if tipo == "paralelos":
            d.setdefault("extensiones", "")
        if tipo in ("profesores", "personal"):
            d.setdefault("bloqueos", "")
        self.ambito.exigir(tipo, d)
        existente = self.repositorios[tipo].obtener(codigo_anterior or d["codigo"])
        self.ambito.exigir(tipo, existente)
        if existente is not None:
            self.ambito.exigir_edicion_compartida(tipo, existente["codigo"])
        objeto = self.constructor.construir(tipo, d)
        if tipo == "paralelos":
            for codigo in objeto.materias:
                if self.constructor.obtener("materias", codigo).nivel != objeto.nivel:
                    raise ValueError("Las materias del paralelo deben corresponder a su nivel.")
        if codigo_anterior is not None:
            codigo_anterior = codigo_valido(codigo_anterior)
            anterior = self.repositorios[tipo].obtener(codigo_anterior)
            if anterior is None:
                raise ValueError("El registro ya no existe.")
            permitidos = CAMPOS_OPERATIVOS.get(tipo, ())
            identidad_cambia = any(str(valor) != str(anterior[campo])
                                   for campo, valor in d.items() if campo in anterior and campo not in permitidos)
            if identidad_cambia:
                self._exigir_libre(tipo, codigo_anterior)
        self.repositorios[tipo].guardar(d, codigo_anterior)
        return objeto

    def eliminar(self, tipo, codigo):
        with self.transaccion():
            self.sesion.exigir("materias")
            if tipo not in CATALOGOS:
                raise ValueError("Catálogo no permitido.")
            codigo = codigo_valido(codigo)
            self.ambito.exigir(tipo, self.repositorios[tipo].obtener(codigo))
            self.ambito.exigir_edicion_compartida(tipo, codigo)
            self._exigir_libre(tipo, codigo)
            self.repositorios[tipo].eliminar(codigo)
            self._auditar("Eliminar registro", tipo, codigo)

    def duplicar_materia(self, origen, codigo, nombre=None):
        with self.transaccion():
            self.sesion.exigir("materias")
            materia = self.constructor.obtener("materias", origen)
            copia = materia.duplicar(codigo, nombre)
            self.repositorios["materias"].guardar({
                "codigo": copia.codigo, "nombre": copia.nombre, "nivel": copia.nivel,
                "horas_teoria": copia.horas_teoria, "horas_practica": copia.horas_practica,
            })
            self._auditar("Duplicar materia", "materias", f"{materia.codigo} → {copia.codigo}")
            return copia

    def estimar_paralelos(self, demanda, cupo):
        self.sesion.exigir("materias")
        demanda = entero_positivo(demanda, "Demanda")
        cupo = entero_positivo(cupo, "Cupo por paralelo")
        return (demanda + cupo - 1) // cupo

    def _auditar(self, accion, tipo, codigo):
        if self.administracion is not None:
            self.administracion.registrar(self.sesion.usuario.codigo, accion, f"{tipo} / {codigo}")
