"""Interfaces que los casos de uso necesitan de la infraestructura."""

from collections.abc import Mapping
from datetime import datetime
from typing import Protocol

from citas_api.dominio.modelos import Cita, Profesional


class RepositorioCitas(Protocol):
    def inicializar(self) -> None: ...

    def reservar_cita(
        self,
        especialidad: str,
        paciente: str,
        telefono: str,
        inicio: datetime,
        fin: datetime,
    ) -> tuple[int, Profesional] | None: ...

    def obtener_cita(self, cita_id: int) -> Cita | None: ...

    def cancelar_cita(self, cita_id: int) -> None: ...

    def historial(self, telefono: str) -> list[Mapping[str, object]]: ...


class Notificador(Protocol):
    def enviar(self, destinatario: str, asunto: str, cuerpo: str) -> None: ...
