from src.modelos.validacion_asignacion import CADENA_ASIGNACION, CADENA_REGLAS, validar_cruces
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
        validar_cruces(self, propuesta, existentes)

    def revisar_reglas(self, propuesta, existentes):
        CADENA_REGLAS.validar(self, propuesta, existentes)

    def validar_asignacion(self, propuesta, existentes):
        CADENA_ASIGNACION.validar(self, propuesta, existentes)

    def revisar_pendientes(self):
        pendientes = []
        for clase in self.clases:
            if not clase.esta_completa():
                pendientes.append(clase.codigo)
        return pendientes

    def validar_tutoria(self, propuesta, pendientes_base):
        if propuesta.tipo == "tutoria" and pendientes_base:
            raise ValueError("Completa primero el horario base del paralelo para registrar tutorías.")
