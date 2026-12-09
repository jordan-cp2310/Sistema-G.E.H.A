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




