"""Dobles de persistencia y notificación para probar casos de uso sin I/O."""

from dataclasses import replace
from datetime import datetime

from citas_api.dominio.agenda import Franja, solapa
from citas_api.dominio.modelos import Cita, Profesional
from citas_api.dominio.reglas import PROFESIONALES


class RepositorioEnMemoria:
    def __init__(self) -> None:
        self.profesionales = [
            Profesional(id, nombre, especialidad)
            for id, (nombre, especialidad) in enumerate(PROFESIONALES, start=1)
        ]
        self.citas: dict[int, Cita] = {}
        self._siguiente_id = 1

    def inicializar(self) -> None:
        pass

    def reservar_cita(
        self,
        especialidad: str,
        paciente: str,
        telefono: str,
        inicio: datetime,
        fin: datetime,
    ) -> tuple[int, Profesional] | None:
        profesional = next(
            (
                p
                for p in self.profesionales
                if p.especialidad == especialidad
                and not any(
                    cita.estado == "activa"
                    and solapa(
                        Franja(p.id, inicio, fin),
                        Franja(cita.profesional_id, cita.inicio, cita.fin),
                    )
                    for cita in self.citas.values()
                )
            ),
            None,
        )
        if profesional is None:
            return None
        cita_id = self._siguiente_id
        self._siguiente_id += 1
        self.citas[cita_id] = Cita(
            id=cita_id,
            profesional_id=profesional.id,
            paciente=paciente,
            telefono=telefono,
            especialidad=especialidad,
            inicio=inicio,
            fin=fin,
            estado="activa",
        )
        return cita_id, profesional

    def obtener_cita(self, cita_id: int) -> Cita | None:
        return self.citas.get(cita_id)

    def cancelar_cita(self, cita_id: int) -> None:
        cita = self.citas[cita_id]
        self.citas[cita_id] = replace(cita, estado="cancelada")

    def historial(self, telefono: str) -> list[dict[str, object]]:
        resultado = []
        for cita in self.citas.values():
            if cita.telefono == telefono:
                profesional = next(p for p in self.profesionales if p.id == cita.profesional_id)
                resultado.append(
                    {
                        "id": cita.id,
                        "profesional": profesional.nombre,
                        "especialidad": cita.especialidad,
                        "inicio": cita.inicio.isoformat(),
                        "fin": cita.fin.isoformat(),
                        "estado": cita.estado,
                    }
                )
        return sorted(resultado, key=lambda cita: str(cita["inicio"]))


class NotificadorFalso:
    def __init__(self) -> None:
        self.mensajes: list[tuple[str, str, str]] = []

    def enviar(self, destinatario: str, asunto: str, cuerpo: str) -> None:
        self.mensajes.append((destinatario, asunto, cuerpo))
