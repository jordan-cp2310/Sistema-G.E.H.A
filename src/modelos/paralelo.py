from src.modelos.validaciones import codigo_valido, texto_obligatorio, entero_positivo
from src.modelos.bloque_horario import minutos, disponible_en


class Paralelo:
    def __init__(self, codigo, nombre, nivel, jornada, cantidad_estudiantes, carrera, periodo, materias, extensiones=()):
        self.codigo = codigo_valido(codigo)
        self.nombre = texto_obligatorio(nombre, "Nombre de paralelo")
        self.nivel = entero_positivo(nivel, "Nivel")
        self.jornada = jornada.strip().lower()
        if self.jornada not in ("mañana", "tarde", "noche"):
            raise ValueError("La jornada debe ser mañana, tarde o noche.")
        self.cantidad_estudiantes = entero_positivo(cantidad_estudiantes, "Estudiantes")
        self.carrera = carrera
        self.periodo = periodo
        self.materias = materias
        self.extensiones = tuple(extensiones)
        for materia in materias:
            if materia not in carrera.materias:
                raise ValueError("La materia del paralelo debe estar en su carrera.")

    def cambiar_cupo(self, cantidad):
        self.cantidad_estudiantes = entero_positivo(cantidad, "Estudiantes")

    def agregar_materia(self, materia):
        if materia not in self.carrera.materias:
            raise ValueError("La materia no pertenece a la carrera.")
        if materia not in self.materias:
            self.materias.append(materia)

    def quitar_materia(self, materia):
        self.materias.remove(materia)

    def permite_hora(self, bloque):
        limites = {"mañana": (360, 720), "tarde": (720, 1080), "noche": (1080, 1439)}
        inicio, fin = limites[self.jornada]
        return (minutos(bloque.inicio) >= inicio and minutos(bloque.fin) <= fin
                or disponible_en(self.extensiones, bloque))
