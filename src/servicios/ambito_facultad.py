"""Alcance académico por facultad, separado de la presentación y de SQL.

Los recursos y materias son institucionales: pueden compartirse. Carrera y
paralelo determinan la pertenencia académica. Una cuenta sin adscripción es
coordinación institucional (compatibilidad con bases anteriores).
"""
from src.modelos.validaciones import lista_textos


class AmbitoFacultad:
    def __init__(self, repositorios, sesion):
        self.repositorios = repositorios
        self.sesion = sesion

    @property
    def facultad(self):
        return self.sesion.usuario.facultad if self.sesion.usuario else None

    def permite(self, tipo, fila):
        if not self.facultad:
            return True
        if tipo == "facultades":
            return fila["codigo"] == self.facultad
        if tipo == "carreras":
            return fila["facultad"] == self.facultad
        if tipo == "paralelos":
            carrera = self.repositorios["carreras"].obtener(fila["carrera"])
            return carrera is not None and self.permite("carreras", carrera)
        return True

    def exigir(self, tipo, fila):
        if fila is not None and not self.permite(tipo, fila):
            raise PermissionError("El registro pertenece a otra facultad.")

    def permite_horario(self, fila):
        if not self.facultad:
            return True
        codigos = set(lista_textos(fila["paralelos"]))
        # También protege horarios heredados que no declaraban su alcance.
        codigos.update(c["paralelo"] for c in self.repositorios["clases"].listar()
                       if c["horario"] == fila["codigo"])
        # Para horarios antiguos sin alcance explícito se consulta al responsable.
        if not codigos:
            usuario = self.sesion.usuarios.obtener(fila["responsable"])
            return usuario is not None and usuario.get("facultad") == self.facultad
        grupos = [self.repositorios["paralelos"].obtener(c) for c in codigos]
        return all(g is not None and self.permite("paralelos", g) for g in grupos)

    def exigir_edicion_compartida(self, tipo, codigo):
        """No permite alterar recursos usados por horarios de otra facultad."""
        if not self.facultad:
            return
        campos = {"materias": "materia", "profesores": "profesor", "espacios": "aula",
                  "personal": "personal_apoyo", "bloques": "bloque_horario"}
        for horario in self.repositorios["horarios"].listar():
            if self.permite_horario(horario):
                continue
            if tipo == "periodos" and horario["periodo"] == codigo:
                raise PermissionError("Periodo compartido: solicita el cambio a coordinación institucional.")
            campo = campos.get(tipo)
            if campo and any(c["horario"] == horario["codigo"] and codigo in lista_textos(str(c[campo]))
                             for c in self.repositorios["clases"].listar()):
                raise PermissionError("Recurso compartido: solicita el cambio a coordinación institucional.")
