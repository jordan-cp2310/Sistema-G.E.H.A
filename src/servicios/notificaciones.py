from dataclasses import dataclass


@dataclass(frozen=True)
class CambioHorario:
    codigo: str
    estado: str
    facultad: str | None
    fecha: str


class CambiosHorario:
    def __init__(self):
        self._observadores = []

    def suscribir(self, observador):
        self._observadores.append(observador)

    def publicar(self, evento):
        for observador in self._observadores:
            observador(evento)
