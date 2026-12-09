from src.modelos.validaciones import codigo_valido, texto_obligatorio


class Horario:
    def __init__(self, codigo, nombre, periodo, responsable, version=1, estado="borrador",
                 raiz=None, origen="", paralelos=(), clases=()):
        self.codigo = codigo_valido(codigo)
        self.nombre = texto_obligatorio(nombre, "Nombre del horario")
        self.periodo = periodo
        self.responsable = responsable
        self._version = version
        self._estado = estado
        self.raiz = raiz or self.codigo
        self.origen = origen
        self.paralelos = tuple(paralelos)
        self._clases = []
        for clase in clases:
            self._vincular_clase(clase)

    @property
    def version(self):
        return self._version

    @property
    def estado(self):
        return self._estado

    @property
    def clases(self):
        return tuple(self._clases)

    def exigir_borrador(self):
        if self.estado != "borrador":
            raise ValueError("La versión está protegida. Crea una revisión para realizar cambios.")

    def crear_revision(self, codigo, responsable):
        if self.estado != "aprobado":
            raise ValueError("Selecciona la versión aprobada vigente para crear una revisión.")
        return Horario(codigo, self.nombre, self.periodo, responsable, self.version + 1,
                       raiz=self.raiz, origen=self.codigo, paralelos=self.paralelos)

    def registrar_aprobacion(self):
        self.exigir_borrador()
        self._estado = "aprobado"

    def agregar_clase(self, clase):
        self.exigir_borrador()
        self._vincular_clase(clase)

    def _vincular_clase(self, clase):
        clase.horario = self
        self._clases.append(clase)

    def quitar_clase(self, clase):
        self.exigir_borrador()
        self._clases.remove(clase)
        clase.horario = None

    def revisar_cruces(self, propuesta, existentes):
        for clase in existentes:
            if not clase.bloque_horario.se_cruza_con(propuesta.bloque_horario):
                continue
            if clase.paralelo.codigo == propuesta.paralelo.codigo:
                raise ValueError("Cruce de paralelo con la clase " + clase.codigo)
            if clase.profesor.codigo == propuesta.profesor.codigo:
                raise ValueError("Cruce de profesor con la clase " + clase.codigo)
            if clase.aula.codigo == propuesta.aula.codigo:
                raise ValueError("Cruce de espacio con la clase " + clase.codigo)
            for persona in propuesta.personal_apoyo:
                for asignada in clase.personal_apoyo:
                    if persona.codigo == asignada.codigo:
                        raise ValueError("Cruce de personal de apoyo con la clase " + clase.codigo)

    def revisar_reglas(self, propuesta, existentes):
        if not propuesta.esta_completa():
            raise ValueError("La clase necesita profesor, espacio y bloque horario.")
        if propuesta.paralelo.periodo.codigo != self.periodo.codigo:
            raise ValueError("El paralelo y el horario deben pertenecer al mismo periodo.")
        if self.paralelos and propuesta.paralelo.codigo not in self.paralelos:
            raise ValueError("El paralelo está fuera del alcance de este horario.")
        if propuesta.materia.codigo not in propuesta.paralelo.materias:
            raise ValueError("La materia no está asignada a ese paralelo.")
        if not propuesta.profesor.puede_dar_materia(propuesta.materia.codigo):
            raise ValueError("El profesor no está habilitado para esa materia.")
        bloque = propuesta.bloque_horario
        if not self.periodo.permite_hora(bloque) or not propuesta.paralelo.permite_hora(bloque):
            raise ValueError("El bloque no respeta la jornada, días o descansos.")
        if not propuesta.profesor.esta_disponible(bloque):
            raise ValueError("El profesor no está disponible en ese bloque.")
        # Polimorfismo: Aula y Laboratorio resuelven la misma operación.
        if not propuesta.aula.sirve_para_clase(propuesta):
            raise ValueError("El espacio no cumple cupo, laboratorio, equipos o bloqueos.")
        carga_profesor = propuesta.duracion
        carga_materia = propuesta.duracion
        for clase in existentes:
            if clase.profesor.codigo == propuesta.profesor.codigo:
                carga_profesor += clase.duracion
            if (clase.paralelo.codigo == propuesta.paralelo.codigo
                    and clase.materia.codigo == propuesta.materia.codigo and clase.tipo == propuesta.tipo):
                carga_materia += clase.duracion
        if carga_profesor > propuesta.profesor.horas_maximas * 60:
            raise ValueError("La asignación supera la carga semanal del profesor.")
        horas = propuesta.materia.horas_teoria
        if propuesta.tipo == "practica":
            horas = propuesta.materia.horas_practica
        if propuesta.tipo != "tutoria" and carga_materia > horas * 60:
            raise ValueError("La asignación supera las horas de ese tipo para la materia y paralelo.")
        for persona in propuesta.personal_apoyo:
            if not persona.esta_disponible(bloque):
                raise ValueError("El personal de apoyo no está disponible.")
            carga = propuesta.duracion
            for clase in existentes:
                for asignada in clase.personal_apoyo:
                    if asignada.codigo == persona.codigo:
                        carga += clase.duracion
            if carga > persona.horas_maximas * 60:
                raise ValueError("La asignación supera la carga del personal de apoyo.")

    def revisar_pendientes(self):
        pendientes = []
        for clase in self.clases:
            if not clase.esta_completa():
                pendientes.append(clase.codigo)
        return pendientes

    def validar_tutoria(self, propuesta, pendientes_base):
        if propuesta.tipo == "tutoria" and pendientes_base:
            raise ValueError("Completa primero el horario base del paralelo para registrar tutorías.")
