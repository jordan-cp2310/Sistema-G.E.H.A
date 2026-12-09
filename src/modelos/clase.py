from src.modelos.validaciones import codigo_valido


class Clase:
    def __init__(self, codigo, materia, paralelo, tipo, necesita_laboratorio, equipos_necesarios):
        self.codigo = codigo_valido(codigo)
        if tipo not in ("teoria", "practica", "tutoria"):
            raise ValueError("El tipo de sesión debe ser teoría, práctica o tutoría.")
        self.tipo = tipo
        self.materia = materia
        self.paralelo = paralelo
        self.necesita_laboratorio = necesita_laboratorio
        self.equipos_necesarios = equipos_necesarios
        self.horario = None
        self.profesor = None
        self.aula = None
        self.bloque_horario = None
        self.personal_apoyo = []

    @property
    def duracion(self):
        if self.bloque_horario is None:
            return 0
        return self.bloque_horario.duracion

    def cambiar_profesor(self, profesor):
        self.profesor = profesor

    def cambiar_aula(self, aula):
        self.aula = aula

    def cambiar_bloque(self, bloque):
        self.bloque_horario = bloque

    def agregar_apoyo(self, persona):
        self.personal_apoyo.append(persona)

    def esta_completa(self):
        return self.profesor is not None and self.aula is not None and self.bloque_horario is not None
