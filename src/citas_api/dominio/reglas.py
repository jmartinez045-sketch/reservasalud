"""Reglas y validaciones puras del dominio de citas."""

from collections.abc import Mapping
from datetime import datetime, time, timedelta

from citas_api.dominio.excepciones import ErrorDominio
from citas_api.dominio.modelos import Cita

DURACIONES = {"cardiologia": 45, "dermatologia": 30, "medicina_general": 30}

PROFESIONALES = [
    ("Dra. Lucía Ferrer", "cardiologia"),
    ("Dr. Andrés Molina", "cardiologia"),
    ("Dra. Carmen Ibáñez", "cardiologia"),
    ("Dr. Pablo Santos", "dermatologia"),
    ("Dra. Elena Vidal", "dermatologia"),
    ("Dr. Javier Ortega", "medicina_general"),
    ("Dra. Nuria Campos", "medicina_general"),
    ("Dr. Sergio Prieto", "medicina_general"),
]


def normalizar_telefono(telefono: str) -> str:
    """Limpia espacios y valida formato telefónico básico."""
    tel = telefono.replace(" ", "")
    numero = tel.lstrip("+")
    if not numero.isdigit() or len(numero) < 9:
        raise ErrorDominio(422, "Teléfono no válido")
    return tel


def _validar_fecha_local(inicio: datetime) -> None:
    if inicio.tzinfo is not None and inicio.utcoffset() is not None:
        raise ErrorDominio(422, "La fecha debe ser local y no incluir zona horaria")


def _validar_inicio(inicio: datetime, ahora: datetime) -> None:
    if inicio < ahora:
        raise ErrorDominio(422, "No se puede reservar en el pasado")
    if inicio.weekday() >= 5:
        raise ErrorDominio(422, "La consulta no abre en fin de semana")
    if inicio.minute % 15 != 0 or inicio.second != 0:
        raise ErrorDominio(422, "Las citas empiezan cada 15 minutos")
    if inicio.time() < time(8, 0) or inicio.time() > time(19, 30):
        raise ErrorDominio(422, "Fuera del horario de consulta")


def _validar_datos_paciente(datos: Mapping[str, object]) -> tuple[str, str]:
    paciente = datos.get("paciente")
    telefono = datos.get("telefono")
    if (
        not isinstance(paciente, str)
        or not paciente
        or not isinstance(telefono, str)
        or not telefono
    ):
        raise ErrorDominio(422, "Faltan datos del paciente")
    return paciente, telefono


def validar_y_calcular_fin(
    datos: Mapping[str, object], ahora: datetime
) -> tuple[str, str, datetime, datetime]:
    """Valida los campos de una reserva y devuelve (especialidad, teléfono, inicio, fin)."""
    especialidad = datos.get("especialidad")
    if not isinstance(especialidad, str) or especialidad not in DURACIONES:
        raise ErrorDominio(422, "Especialidad desconocida")

    _, telefono = _validar_datos_paciente(datos)
    telefono_normalizado = normalizar_telefono(telefono)
    fecha = datos.get("inicio")
    if not isinstance(fecha, str):
        raise ErrorDominio(422, "Fecha no válida")
    try:
        inicio = datetime.fromisoformat(fecha)
    except ValueError:
        raise ErrorDominio(422, "Fecha no válida") from None

    _validar_fecha_local(inicio)
    _validar_inicio(inicio, ahora)
    fin = inicio + timedelta(minutes=DURACIONES[especialidad])
    return especialidad, telefono_normalizado, inicio, fin


def validar_cancelacion(cita: Cita | None, ahora: datetime) -> None:
    if cita is None:
        raise ErrorDominio(404, "La cita no existe")
    if cita.estado != "activa":
        raise ErrorDominio(409, "La cita ya estaba cancelada")
    if cita.inicio < ahora:
        raise ErrorDominio(409, "La cita ya ha pasado")
    if cita.inicio - ahora < timedelta(hours=24):
        raise ErrorDominio(409, "Solo se puede cancelar con 24 horas de antelación")
