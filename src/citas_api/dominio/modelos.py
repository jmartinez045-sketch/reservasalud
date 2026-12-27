"""Tipos de valor compartidos por las capas internas."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Profesional:
    id: int
    nombre: str
    especialidad: str


@dataclass(frozen=True)
class Cita:
    id: int
    profesional_id: int
    paciente: str
    telefono: str
    especialidad: str
    inicio: datetime
    fin: datetime
    estado: str
