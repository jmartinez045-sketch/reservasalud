"""Agenda de los profesionales.

Módulo que entrega el equipo de dominio para la refactorización del Lab 2.
No depende de FastAPI, de SQLAlchemy ni de la red: se prueba en microsegundos.
"""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Franja:
    """Intervalo [inicio, fin) que un profesional tiene ocupado."""

    profesional_id: int
    inicio: datetime
    fin: datetime


def solapa(a: Franja, b: Franja) -> bool:
    """Indica si dos franjas del mismo profesional coinciden en el tiempo."""
    return a.profesional_id == b.profesional_id and a.inicio < b.fin and b.inicio < a.fin
