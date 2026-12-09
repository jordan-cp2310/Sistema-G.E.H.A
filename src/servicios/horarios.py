"""Coordina las operaciones de planificación, revisión y consulta."""
from src.servicios.notificaciones import CambioHorario
from contextlib import nullcontext
from datetime import datetime, timezone
from uuid import uuid4

from src.modelos.clase import Clase
from src.modelos.horario import Horario
from src.modelos.validaciones import codigo_valido, lista_textos, texto_obligatorio
from src.servicios.revision_horarios import FILTROS, comparar_versiones, orden_semanal, revisar_carga


class ServicioHorarios:
    def __init__(self, horarios, clases, catalogos, sesion, transaccion=nullcontext,
                 administracion=None, sugerencias=None, exportador=None, eventos=None, bandeja=None):
        self.horarios = horarios
        self.clases = clases
        self.catalogos = catalogos
        self.sesion = sesion
        self.transaccion = transaccion
        self.administracion = administracion
        self.sugerencias = sugerencias
        self.exportador = exportador
        self.eventos = eventos
        self.bandeja = bandeja

    def listar(self):
        self.sesion.exigir("materias")
        return [fila for fila in self.horarios.listar() if self.catalogos.ambito.permite_horario(fila)]

    def _auditar(self, accion, codigo):
        if self.administracion is not None:
            self.administracion.registrar(self.sesion.usuario.codigo, accion, codigo)

    def _obtener(self, tipo, codigo, modelos):
        llave = (tipo, codigo)
        if llave not in modelos:
            modelos[llave] = self.catalogos.constructor.obtener(tipo, codigo)
        return modelos[llave]

    def crear(self, codigo, nombre, periodo, paralelos=""):
        with self.transaccion():
            self.sesion.exigir("materias")
            if not paralelos and self.catalogos.ambito.facultad:
                paralelos = ",".join(f["codigo"] for f in self.catalogos.listar("paralelos") if f["periodo"] == periodo)
                if not paralelos:
                    raise ValueError("Registra paralelos de tu facultad para este periodo.")
            for grupo in lista_textos(paralelos):
                self.catalogos.obtener_objeto("paralelos", grupo)
            objeto = Horario(codigo, nombre, self.catalogos.obtener_objeto("periodos", periodo),
                             self.sesion.usuario.codigo, paralelos=lista_textos(paralelos))
            self._paralelos(objeto, {})
            self.horarios.guardar(self._datos_horario(objeto))
            self._auditar("Crear horario", objeto.codigo)
            return objeto

    def _datos_horario(self, horario, aprobado_por=None, fecha=""):
        return {"codigo": horario.codigo, "nombre": horario.nombre, "periodo": horario.periodo.codigo,
                "responsable": horario.responsable, "version": horario.version, "estado": horario.estado,
                "raiz": horario.raiz, "origen": horario.origen, "paralelos": ",".join(horario.paralelos),
                "aprobado_por": aprobado_por, "fecha_aprobacion": fecha}

    def _fila_horario(self, codigo):
        fila = self.horarios.obtener(codigo_valido(codigo))
        if fila is None:
            raise ValueError("Selecciona un horario existente.")
        if not self.catalogos.ambito.permite_horario(fila):
            raise PermissionError("El horario pertenece a otra facultad.")
        return fila

    def _horario(self, codigo, clases=()):
        fila = self._fila_horario(codigo)
        periodo = self.catalogos.obtener_objeto("periodos", fila["periodo"])
        return Horario(fila["codigo"], fila["nombre"], periodo, fila["responsable"], fila["version"],
                       fila["estado"], fila["raiz"], fila["origen"], lista_textos(fila["paralelos"]), clases)

    def _filas_clases(self, codigo):
        return [dict(fila) for fila in self.clases.listar() if fila["horario"] == codigo]

    def _filas_para_validar(self, horario):
        vigentes = {}
        for fila in self.horarios.listar():
            if fila["periodo"] != horario.periodo.codigo or fila["estado"] == "histórico":
                continue
            if fila["raiz"] == horario.raiz:
                continue
            if fila["estado"] == "aprobado" or fila["raiz"] not in vigentes:
                vigentes[fila["raiz"]] = fila["codigo"]
        codigos = set(vigentes.values()) | {horario.codigo}
        return [fila for fila in self.clases.listar() if fila["horario"] in codigos]

    def _datos_clase(self, datos, parcial=False):
        d = dict(datos)
        for campo in ("codigo", "horario", "materia", "paralelo", "profesor", "aula", "bloque_horario"):
            if parcial and campo in ("codigo", "profesor", "aula", "bloque_horario") and not d.get(campo):
                d[campo] = ""
            else:
                d[campo] = codigo_valido(d.get(campo, ""))
        d["tipo"] = d.get("tipo", "").strip().lower()
        laboratorio = str(d.get("necesita_laboratorio", 0))
        if laboratorio not in ("0", "1"):
            raise ValueError("Laboratorio requerido: usa 0 (no) o 1 (sí).")
        d["necesita_laboratorio"] = int(laboratorio)
        for campo in ("equipos_necesarios", "personal_apoyo"):
            d[campo] = ",".join(lista_textos(d.get(campo, "")))
        return d

    def _clase(self, d, modelos):
        materia = self._obtener("materias", d["materia"], modelos)
        paralelo = self._obtener("paralelos", d["paralelo"], modelos)
        clase = Clase(d["codigo"] or "PROPUESTA", materia, paralelo, d["tipo"],
                      bool(d["necesita_laboratorio"]), lista_textos(d["equipos_necesarios"]))
        # La clase recibe recursos existentes por sus métodos.
        if d["profesor"]:
            clase.cambiar_profesor(self._obtener("profesores", d["profesor"], modelos))
        if d["aula"]:
            clase.cambiar_aula(self._obtener("espacios", d["aula"], modelos))
        if d["bloque_horario"]:
            clase.cambiar_bloque(self._obtener("bloques", d["bloque_horario"], modelos))
        for codigo in lista_textos(d["personal_apoyo"]):
            clase.agregar_apoyo(self._obtener("personal", codigo, modelos))
        return clase

    def _contexto(self, datos, codigo_anterior, parcial=False):
        d = self._datos_clase(datos, parcial)
        horario = self._horario(d["horario"])
        horario.exigir_borrador()
        modelos = {}
        filas = self._filas_para_validar(horario)
        anteriores = [fila for fila in filas if fila["horario"] == horario.codigo]
        referencia = d["codigo"]
        if codigo_anterior is not None:
            anterior = self.clases.obtener(codigo_valido(codigo_anterior))
            if anterior is None or anterior["horario"] != horario.codigo:
                raise ValueError("La clase a editar debe pertenecer al horario seleccionado.")
            referencia = anterior["referencia"]
            filas = [fila for fila in filas if fila["codigo"] != anterior["codigo"]]
        elif any(fila["referencia"] == referencia for fila in anteriores):
            referencia = uuid4().hex.upper()
        d["referencia"] = referencia
        self.catalogos.obtener_objeto("paralelos", d["paralelo"])
        propuesta = self._clase(d, modelos)
        existentes = [self._clase(fila, modelos) for fila in filas]
        if propuesta.tipo == "tutoria":
            base = [self._clase(fila, modelos) for fila in anteriores
                    if fila["codigo"] != codigo_anterior]
            pendientes = self._carga([propuesta.paralelo], base, modelos)["pendientes"]
            if not propuesta.paralelo.materias:
                raise ValueError("El paralelo necesita una oferta académica para añadir tutorías.")
            horario.validar_tutoria(propuesta, pendientes)
        return d, horario, propuesta, existentes, modelos

    def guardar_clase(self, datos, codigo_anterior=None):
        with self.transaccion():
            self.sesion.exigir("materias")
            if codigo_anterior is not None:
                codigo_anterior = codigo_valido(codigo_anterior)
            d, horario, propuesta, existentes, modelos = self._contexto(datos, codigo_anterior)
            horario.validar_asignacion(propuesta, existentes)
            self.clases.guardar(d, codigo_anterior)
            self._auditar("Editar sesión" if codigo_anterior else "Añadir sesión", f"{horario.codigo} / {d['codigo']}")
            return propuesta

    def agregar_tutoria(self, datos, codigo_anterior=None):
        return self.guardar_clase(dict(datos, tipo="tutoria"), codigo_anterior)

    def sugerir_opciones(self, datos, codigo_anterior=None, prioridad="docente"):
        self.sesion.exigir("materias")
        if codigo_anterior is not None:
            codigo_anterior = codigo_valido(codigo_anterior)
        d, horario, propuesta, existentes, modelos = self._contexto(datos, codigo_anterior, parcial=True)
        profesores = self._recursos("profesores", modelos)
        profesores = [persona for persona in profesores if persona.puede_dar_materia(propuesta.materia.codigo)]
        aulas = self._recursos("espacios", modelos)
        bloques = self._recursos("bloques", modelos)
        if propuesta.bloque_horario is not None:
            bloques = [bloque for bloque in bloques if bloque.duracion == propuesta.duracion]
        return self.sugerencias.sugerir(d, propuesta, horario, existentes, profesores, aulas, bloques, prioridad)

    def _recursos(self, tipo, modelos):
        return [self._obtener(tipo, fila["codigo"], modelos) for fila in self.catalogos.listar(tipo)]

    def eliminar_clase(self, codigo):
        with self.transaccion():
            self.sesion.exigir("materias")
            fila = self.clases.obtener(codigo_valido(codigo))
            if fila is None:
                raise ValueError("Selecciona una sesión existente.")
            self._horario(fila["horario"]).exigir_borrador()
            self.clases.eliminar(fila["codigo"])
            self._auditar("Eliminar sesión", f"{fila['horario']} / {fila['codigo']}")

    def eliminar_horario(self, codigo):
        with self.transaccion():
            self.sesion.exigir("materias")
            horario = self._horario(codigo)
            horario.exigir_borrador()
            self.horarios.eliminar(horario.codigo)
            self._auditar("Eliminar borrador", horario.codigo)

    def crear_revision(self, origen, codigo):
        with self.transaccion():
            self.sesion.exigir("materias")
            base = self._horario(origen)
            nuevo = base.crear_revision(codigo, self.sesion.usuario.codigo)
            if any(fila["raiz"] == base.raiz and fila["estado"] == "borrador" for fila in self.horarios.listar()):
                raise ValueError("Ya existe un borrador de revisión para este horario.")
            self.horarios.guardar(self._datos_horario(nuevo))
            for fila in self._filas_clases(base.codigo):
                codigo_clase = f"{nuevo.codigo}/{fila['referencia']}"
                if self.clases.obtener(codigo_clase) is not None:
                    codigo_clase = f"{nuevo.codigo}/{uuid4().hex.upper()}"
                self.clases.guardar(dict(fila, codigo=codigo_clase, horario=nuevo.codigo))
            self._auditar("Crear revisión", f"{base.codigo} → {nuevo.codigo}")
            return nuevo

    def _paralelos(self, horario, modelos):
        if horario.paralelos:
            grupos = [self._obtener("paralelos", codigo, modelos) for codigo in horario.paralelos]
            if any(grupo.periodo.codigo != horario.periodo.codigo for grupo in grupos):
                raise ValueError("Todos los paralelos deben pertenecer al periodo del horario.")
            return grupos
        return [self._obtener("paralelos", fila["codigo"], modelos) for fila in self.catalogos.listar("paralelos")
                if fila["periodo"] == horario.periodo.codigo]

    def _carga(self, paralelos, clases, modelos):
        materias = {}
        for grupo in paralelos:
            for codigo in grupo.materias:
                materias[codigo] = self._obtener("materias", codigo, modelos)
        return revisar_carga(paralelos, materias, clases)

    def _conflictos(self, horario, propios, modelos):
        filas = self._filas_para_validar(horario)
        externos = [self._clase(fila, modelos) for fila in filas if fila["horario"] != horario.codigo]
        conflictos = []
        for propuesta in propios:
            restantes = externos + [clase for clase in propios if clase is not propuesta]
            try:
                horario.validar_asignacion(propuesta, restantes)
            except ValueError as error:
                conflictos.append((propuesta.codigo, str(error)))
        return conflictos

    def diagnostico(self, codigo):
        self.sesion.exigir("materias")
        horario = self._horario(codigo)
        modelos = {}
        filas = self._filas_clases(horario.codigo)
        clases = [self._clase(fila, modelos) for fila in filas]
        paralelos = self._paralelos(horario, modelos)
        carga = self._carga(paralelos, clases, modelos)
        carga["paralelos"] = [grupo.codigo for grupo in paralelos]
        carga["sin_oferta"] = [grupo.codigo for grupo in paralelos if not grupo.materias]
        carga["conflictos"] = self._conflictos(horario, clases, modelos) if horario.estado == "borrador" else []
        carga["cambios"] = comparar_versiones(self._filas_clases(horario.origen), filas) if horario.origen else []
        return carga

    def listar_notificaciones(self):
        usuario = self.sesion.usuario
        if usuario is None or not usuario.activo:
            raise PermissionError("Inicia sesión para consultar tus notificaciones.")
        return self.bandeja.listar(usuario.codigo) if self.bandeja else []

    def _notificar_estado(self, codigo, estado, paralelos):
        if not self.eventos:
            return
        facultades = {self.catalogos.constructor.obtener("paralelos", p).carrera.facultad.codigo
                      for p in paralelos}
        facultad = next(iter(facultades)) if len(facultades) == 1 else None
        self.eventos.publicar(CambioHorario(
            codigo, estado, facultad, datetime.now(timezone.utc).isoformat(timespec="seconds")
        ))

    def registrar_aprobacion(self, codigo):
        with self.transaccion():
            self.sesion.exigir("aprobar")
            horario = self._horario(codigo)
            horario.exigir_borrador()
            revision = self.diagnostico(codigo)
            if not revision["paralelos"] or revision["sin_oferta"] or not revision["previstos"]:
                raise ValueError("Registra la oferta académica de todos los paralelos del horario.")
            if revision["pendientes"] or revision["conflictos"]:
                raise ValueError("Resuelve las horas pendientes y los conflictos antes de aprobar.")
            for fila in self.horarios.listar():
                if fila["estado"] != "aprobado" or fila["periodo"] != horario.periodo.codigo:
                    continue
                if fila["raiz"] == horario.raiz:
                    self.horarios.guardar(dict(fila, estado="histórico"), fila["codigo"])
                    self._notificar_estado(fila["codigo"], "histórico", lista_textos(fila["paralelos"]))
                elif set(revision["paralelos"]).intersection(lista_textos(fila["paralelos"])):
                    raise ValueError("Otro horario vigente ya cubre uno de los paralelos seleccionados.")
            horario.paralelos = tuple(revision["paralelos"])
            horario.registrar_aprobacion()
            fecha = datetime.now(timezone.utc).isoformat(timespec="seconds")
            self.horarios.guardar(self._datos_horario(horario, self.sesion.usuario.codigo, fecha), horario.codigo)
            self._auditar("Registrar aprobación interna", horario.codigo)
            self._notificar_estado(horario.codigo, "aprobado", horario.paralelos)
            return horario

    def consultar(self, codigo, filtros=None):
        self.sesion.exigir("materias")
        horario = self._horario(codigo)
        filtros = filtros or {}
        if set(filtros) - set(FILTROS):
            raise ValueError("Filtro de horario no reconocido.")
        modelos = {}
        resultado = []
        for fila in self._filas_clases(horario.codigo):
            clase = self._clase(fila, modelos)
            bloque = clase.bloque_horario
            fila.update(dia=bloque.dia, inicio=bloque.inicio, fin=bloque.fin, duracion=bloque.duracion,
                        facultad=clase.paralelo.carrera.facultad.codigo, carrera=clase.paralelo.carrera.codigo,
                        nivel=clase.paralelo.nivel, jornada=clase.paralelo.jornada, materia_nombre=clase.materia.nombre,
                        profesor_nombre=clase.profesor.nombre, aula_nombre=clase.aula.nombre)
            if all(not valor or str(fila[campo]).casefold() == str(valor).strip().casefold()
                   for campo, valor in filtros.items()):
                resultado.append(fila)
        return sorted(resultado, key=orden_semanal)

    def listar_clases(self, horario):
        return self.consultar(horario)

    def resumen(self, codigo):
        self.sesion.exigir("materias")
        self._fila_horario(codigo)
        modelos = {}
        clases = [self._clase(fila, modelos) for fila in self._filas_clases(codigo_valido(codigo))]
        horario = self._horario(codigo, clases)
        return horario, sum(clase.duracion for clase in clases)

    def exportar_pdf(self, codigo, ruta, filtros=None):
        self.sesion.exigir("exportar")
        fila = self._fila_horario(codigo)
        if fila["estado"] == "borrador":
            raise ValueError("Selecciona una versión aprobada o histórica para exportar.")
        sesiones = self.consultar(codigo, filtros)
        if not sesiones:
            raise ValueError("La consulta no tiene sesiones para exportar.")
        config = self.administracion.leer_configuracion() if self.administracion is not None else {}
        if self.administracion is not None and self.administracion.es_archivo_activo(ruta):
            raise ValueError("El archivo PDF debe guardarse fuera de la base activa.")
        self.exportador.exportar(ruta, fila, sesiones, filtros or {}, config)
        self._auditar("Exportar PDF", fila["codigo"])

