"""Construye objetos del dominio a partir de registros. Recibe repositorios."""
from src.servicios.materia_builder import MateriaBuilder
from src.modelos.facultad import Facultad
from src.modelos.carrera import Carrera
from src.modelos.periodo import Periodo
from src.modelos.paralelo import Paralelo
from src.modelos.profesor import Profesor
from src.modelos.aula import Aula
from src.modelos.laboratorio import Laboratorio
from src.modelos.personal_apoyo import PersonalApoyo
from src.modelos.bloque_horario import BloqueHorario, leer_franjas
from src.modelos.validaciones import codigo_valido, lista_textos


class ConstructorModelos:
    def __init__(self, repositorios):
        self.repositorios = repositorios

    def obtener(self, tipo, codigo):
        fila = self.repositorios[tipo].obtener(codigo_valido(codigo))
        if fila is None:
            raise ValueError("No existe " + tipo + " con código " + str(codigo))
        return self.construir(tipo, fila)

    def numero(self, datos, campo):
        valor = datos[campo]
        if type(valor) is not int and type(valor) is not str:
            raise ValueError(campo + " debe ser un entero.")
        try:
            return int(valor)
        except ValueError:
            raise ValueError(campo + " debe ser un entero.")

    def materias(self, texto):
        codigos = lista_textos(texto)
        for codigo in codigos:
            self.obtener("materias", codigo)
        return codigos

    def construir(self, tipo, d):
        if tipo == "facultades":
            return Facultad(d["codigo"], d["nombre"])
        if tipo == "materias":
            return (MateriaBuilder().con_identidad(d["codigo"], d["nombre"])
                    .de_nivel(self.numero(d, "nivel"))
                    .con_horas(self.numero(d, "horas_teoria"), self.numero(d, "horas_practica")).construir())
        if tipo == "carreras":
            return Carrera(d["codigo"], d["nombre"], self.obtener("facultades", d["facultad"]), self.materias(d["materias"]))
        if tipo == "periodos":
            dias = []
            for parte in d["dias_clase"].split(","):
                if parte.strip():
                    dias.append(parte.strip().capitalize())
            return Periodo(d["codigo"], d["nombre"], d["fecha_inicio"], d["fecha_fin"], dias,
                           leer_franjas(d["jornadas"]), leer_franjas(d["descansos"]))
        if tipo == "paralelos":
            return Paralelo(d["codigo"], d["nombre"], self.numero(d, "nivel"), d["jornada"],
                            self.numero(d, "cantidad_estudiantes"), self.obtener("carreras", d["carrera"]),
                            self.obtener("periodos", d["periodo"]), self.materias(d["materias"]),
                            leer_franjas(d.get("extensiones", "")))
        if tipo == "profesores":
            return Profesor(d["codigo"], d["nombre"], self.materias(d["materias"]),
                            leer_franjas(d["disponibilidad"]), self.numero(d, "horas_maximas"),
                            leer_franjas(d.get("bloqueos", "")))
        if tipo == "personal":
            return PersonalApoyo(d["codigo"], d["nombre"], d["funcion"], leer_franjas(d["disponibilidad"]), self.numero(d, "horas_maximas"),
                            leer_franjas(d.get("bloqueos", "")))
        if tipo == "espacios":
            tipo_espacio = d["tipo"].strip().lower()
            if tipo_espacio == "aula":
                return Aula(d["codigo"], d["nombre"], self.numero(d, "capacidad"), d["ubicacion"],
                            lista_textos(d["equipos"]), leer_franjas(d["horas_bloqueadas"]))
            if tipo_espacio == "laboratorio":
                return Laboratorio(d["codigo"], d["nombre"], self.numero(d, "capacidad"), d["ubicacion"],
                                   lista_textos(d["equipos"]), leer_franjas(d["horas_bloqueadas"]),
                                   d["tipo_laboratorio"], self.numero(d, "puestos_disponibles"))
            raise ValueError("El espacio debe ser aula o laboratorio.")
        if tipo == "bloques":
            return BloqueHorario(d["codigo"], d["dia"], d["inicio"], d["fin"])
        raise ValueError("Tipo de catálogo desconocido.")

