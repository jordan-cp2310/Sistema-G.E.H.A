"""Demuestra objetos, inyección por método y polimorfismo sin abrir SQLite."""
from src.servicios.materia_builder import MateriaBuilder
from src.modelos.facultad import Facultad
from src.modelos.carrera import Carrera
from src.modelos.periodo import Periodo
from src.modelos.paralelo import Paralelo
from src.modelos.profesor import Profesor
from src.modelos.aula import Aula
from src.modelos.laboratorio import Laboratorio
from src.modelos.bloque_horario import BloqueHorario
from src.modelos.clase import Clase
from src.modelos.horario import Horario


def demostrar():
    materia = (MateriaBuilder().con_identidad("POO", "Programación")
               .de_nivel(3).con_horas(2, 2).construir())
    copia = materia.duplicar("POO-COPIA", "Programación de ejemplo")
    print("Prototype:", copia.codigo, copia.nombre, copia.horas_semanales, "horas semanales.")
    facultad = Facultad("F","Tecnologías")
    carrera = Carrera("SOFT","Software",facultad,[materia.codigo])
    bloque = BloqueHorario("B1","Lunes","08:00","09:00")
    jornada = BloqueHorario("J","Lunes","08:00","12:00")
    periodo = Periodo("P","Periodo de ejemplo","2026-10-01","2027-02-01",["Lunes"],[jornada],[])
    paralelo = Paralelo("A","Tercero A",3,"mañana",20,carrera,periodo,[materia.codigo])
    profesor = Profesor("PRO","Docente",[materia.codigo],[jornada],4)
    aula = Aula("AU","Aula",30,"Edificio A",["PROYECTOR"],[])
    laboratorio = Laboratorio("LAB","Laboratorio",30,"Edificio B",["PC"],[],"Informática",25)
    clase = Clase("C1",materia,paralelo,"practica",True,["PC"])
    clase.cambiar_profesor(profesor)
    clase.cambiar_bloque(bloque)
    print("Inyección: Clase recibió Profesor y BloqueHorario existentes.")
    for espacio in [aula,laboratorio]:
        clase.cambiar_aula(espacio)
        print(espacio.nombre,"sirve para la sesión:",espacio.sirve_para_clase(clase))
    horario = Horario("H","Horario de ejemplo",periodo,1)
    horario.revisar_reglas(clase,[])
    horario.revisar_cruces(clase,[])
    horario.agregar_clase(clase)
    print("Sesiones del horario:",len(horario.clases))
    print("Duración en minutos:",clase.duracion)
    print("Horas semanales de la materia:",materia.horas_semanales)


if __name__ == "__main__":
    demostrar()
