"""Servicio de citas de ReservaSalud (refactorizado: puertos, V(G) y SQL seguro)."""

import os
import smtplib
from collections.abc import Callable
from datetime import datetime, time, timedelta
from email.message import EmailMessage
from typing import Any

from fastapi import HTTPException
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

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

NotificadorSMS = Callable[[str, str, str], None]
Reloj = Callable[[], datetime]


def normalizar_telefono(telefono: str) -> str:
    """Limpia espacios y valida formato telefónico básico."""
    tel = telefono.replace(" ", "")
    numero = tel.lstrip("+")
    if not numero.isdigit() or len(numero) < 9:
        raise HTTPException(status_code=422, detail="Teléfono no válido")
    return tel


def _validar_inicio(inicio: datetime, ahora: datetime) -> None:
    if inicio < ahora:
        raise HTTPException(status_code=422, detail="No se puede reservar en el pasado")
    if inicio.weekday() >= 5:
        raise HTTPException(status_code=422, detail="La consulta no abre en fin de semana")
    if inicio.minute % 15 != 0 or inicio.second != 0:
        raise HTTPException(status_code=422, detail="Las citas empiezan cada 15 minutos")
    if inicio.time() < time(8, 0) or inicio.time() > time(19, 30):
        raise HTTPException(status_code=422, detail="Fuera del horario de consulta")


def validar_y_calcular_fin(
    datos: dict[str, Any], ahora: datetime
) -> tuple[str, str, datetime, datetime]:
    """Valida los campos de una reserva y devuelve (esp, tel, inicio, fin)."""
    esp = datos.get("especialidad")
    if esp not in DURACIONES:
        raise HTTPException(status_code=422, detail="Especialidad desconocida")
    if not datos.get("paciente") or not datos.get("telefono"):
        raise HTTPException(status_code=422, detail="Faltan datos del paciente")

    tel = normalizar_telefono(datos["telefono"])
    try:
        inicio = datetime.fromisoformat(datos.get("inicio", ""))
    except ValueError:
        raise HTTPException(status_code=422, detail="Fecha no válida") from None

    _validar_inicio(inicio, ahora)
    fin = inicio + timedelta(minutes=DURACIONES[esp])
    return esp, tel, inicio, fin


def _crear_notificador_smtp(host: str, port: int) -> NotificadorSMS:
    def _enviar(destinatario: str, asunto: str, cuerpo: str) -> None:
        msg = EmailMessage()
        msg["From"] = "avisos@reservasalud.test"
        msg["To"] = destinatario
        msg["Subject"] = asunto
        msg.set_content(cuerpo)
        with smtplib.SMTP(host, port, timeout=10) as smtp:
            smtp.send_message(msg)

    return _enviar


def _validar_cancelacion(fila: Any, ahora: datetime) -> None:
    if fila is None:
        raise HTTPException(status_code=404, detail="La cita no existe")
    if fila.estado != "activa":
        raise HTTPException(status_code=409, detail="La cita ya estaba cancelada")
    if fila.inicio < ahora:
        raise HTTPException(status_code=409, detail="La cita ya ha pasado")
    if fila.inicio - ahora < timedelta(hours=24):
        raise HTTPException(
            status_code=409, detail="Solo se puede cancelar con 24 horas de antelación"
        )


class ServicioCitas:
    def __init__(
        self,
        engine: Engine | None = None,
        reloj: Reloj | None = None,
        notificador: NotificadorSMS | None = None,
        crear_esquema: bool = True,
    ):
        if engine is None:
            url = os.environ.get(
                "DATABASE_URL",
                "postgresql+psycopg://reservasalud:reservasalud@localhost:15432/reservasalud",
            )
            engine = create_engine(url)
        self.engine = engine
        self.reloj: Reloj = reloj or datetime.now
        smtp_host = os.environ.get("SMTP_HOST", "localhost")
        smtp_port = int(os.environ.get("SMTP_PORT", "11025"))
        self.notificador: NotificadorSMS = notificador or _crear_notificador_smtp(
            smtp_host, smtp_port
        )
        if crear_esquema:
            self.crear_tablas()

    def crear_tablas(self):
        with self.engine.begin() as conn:
            conn.execute(
                text(
                    "CREATE TABLE IF NOT EXISTS profesionales ("
                    " id SERIAL PRIMARY KEY, nombre TEXT NOT NULL,"
                    " especialidad TEXT NOT NULL)"
                )
            )
            conn.execute(
                text(
                    "CREATE TABLE IF NOT EXISTS citas ("
                    " id SERIAL PRIMARY KEY,"
                    " profesional_id INTEGER NOT NULL REFERENCES profesionales(id),"
                    " paciente TEXT NOT NULL, telefono TEXT NOT NULL,"
                    " especialidad TEXT NOT NULL, inicio TIMESTAMP NOT NULL,"
                    " fin TIMESTAMP NOT NULL, estado TEXT NOT NULL DEFAULT 'activa')"
                )
            )
            n = conn.execute(text("SELECT count(*) FROM profesionales")).scalar()
            if n == 0:
                for nombre, esp in PROFESIONALES:
                    conn.execute(
                        text("INSERT INTO profesionales (nombre, especialidad) VALUES (:n, :e)"),
                        {"n": nombre, "e": esp},
                    )

    def reservar(self, datos):
        ahora = self.reloj()
        esp, tel, inicio, fin = validar_y_calcular_fin(datos, ahora)

        with self.engine.begin() as conn:
            profs = conn.execute(
                text("SELECT id, nombre FROM profesionales WHERE especialidad = :e ORDER BY id"),
                {"e": esp},
            ).all()
            elegido = None
            for p in profs:
                ocupado = conn.execute(
                    text(
                        "SELECT count(*) FROM citas WHERE profesional_id = :p"
                        " AND inicio = :i AND estado = 'activa'"
                    ),
                    {"p": p.id, "i": inicio},
                ).scalar()
                if ocupado == 0:
                    elegido = p
                    break
            if elegido is None:
                raise HTTPException(status_code=409, detail="No hay profesionales libres")
            nuevo_id = conn.execute(
                text(
                    "INSERT INTO citas (profesional_id, paciente, telefono, especialidad,"
                    " inicio, fin) VALUES (:p, :pa, :t, :e, :i, :f) RETURNING id"
                ),
                {
                    "p": elegido.id,
                    "pa": datos["paciente"],
                    "t": tel,
                    "e": esp,
                    "i": inicio,
                    "f": fin,
                },
            ).scalar()

        destinatario = tel.lstrip("+") + "@sms.reservasalud.test"
        cuerpo = (
            f"ReservaSalud: cita de {esp} el {inicio.strftime('%d/%m/%Y')}"
            f" a las {inicio.strftime('%H:%M')} con {elegido.nombre}. Ref. {nuevo_id}"
        )
        self.notificador(destinatario, "Cita confirmada", cuerpo)

        return {
            "id": nuevo_id,
            "profesional": elegido.nombre,
            "especialidad": esp,
            "inicio": inicio.isoformat(),
            "fin": fin.isoformat(),
        }

    def cancelar(self, cita_id):
        ahora = self.reloj()
        with self.engine.begin() as conn:
            fila = conn.execute(
                text("SELECT id, telefono, especialidad, inicio, estado FROM citas WHERE id = :id"),
                {"id": cita_id},
            ).first()
            _validar_cancelacion(fila, ahora)
            conn.execute(
                text("UPDATE citas SET estado = 'cancelada' WHERE id = :id"), {"id": cita_id}
            )

        destinatario = fila.telefono.lstrip("+") + "@sms.reservasalud.test"
        cuerpo = (
            f"ReservaSalud: se ha cancelado su cita de {fila.especialidad} del"
            f" {fila.inicio.strftime('%d/%m/%Y')} a las {fila.inicio.strftime('%H:%M')}."
            f" Ref. {cita_id}"
        )
        self.notificador(destinatario, "Cita cancelada", cuerpo)

    def historial(self, telefono):
        tel = telefono.replace(" ", "")
        with self.engine.connect() as conn:
            filas = conn.execute(
                text(
                    "SELECT id, profesional_id, especialidad, inicio, fin, estado FROM citas"
                    " WHERE telefono = :tel ORDER BY inicio"
                ),
                {"tel": tel},
            ).all()
            resultado = []
            for f in filas:
                nombre = conn.execute(
                    text("SELECT nombre FROM profesionales WHERE id = :id"),
                    {"id": f.profesional_id},
                ).scalar()
                resultado.append(
                    {
                        "id": f.id,
                        "profesional": nombre,
                        "especialidad": f.especialidad,
                        "inicio": f.inicio.isoformat(),
                        "fin": f.fin.isoformat(),
                        "estado": f.estado,
                    }
                )
        return resultado
