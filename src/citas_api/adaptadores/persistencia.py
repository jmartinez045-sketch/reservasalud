"""Adaptador SQLAlchemy para el repositorio de citas."""

from datetime import datetime
from typing import cast

from sqlalchemy import Engine, create_engine, text

from citas_api.aplicacion.puertos import RepositorioCitas
from citas_api.dominio.modelos import Cita, Profesional
from citas_api.dominio.reglas import PROFESIONALES


class RepositorioSQLAlchemy(RepositorioCitas):
    def __init__(self, engine: Engine) -> None:
        self.engine = engine

    def inicializar(self) -> None:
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
            total = conn.execute(text("SELECT count(*) FROM profesionales")).scalar()
            if total == 0:
                for nombre, especialidad in PROFESIONALES:
                    conn.execute(
                        text(
                            "INSERT INTO profesionales (nombre, especialidad)"
                            " VALUES (:nombre, :especialidad)"
                        ),
                        {"nombre": nombre, "especialidad": especialidad},
                    )

    def reservar_cita(
        self,
        especialidad: str,
        paciente: str,
        telefono: str,
        inicio: datetime,
        fin: datetime,
    ) -> tuple[int, Profesional] | None:
        with self.engine.begin() as conn:
            profesionales = (
                conn.execute(
                    text(
                        "SELECT id, nombre, especialidad FROM profesionales"
                        " WHERE especialidad = :especialidad ORDER BY id FOR UPDATE"
                    ),
                    {"especialidad": especialidad},
                )
                .mappings()
                .all()
            )
            for fila in profesionales:
                profesional = Profesional(**fila)
                ocupado = conn.execute(
                    text(
                        "SELECT EXISTS (SELECT 1 FROM citas"
                        " WHERE profesional_id = :profesional_id"
                        " AND estado = 'activa' AND inicio < :fin AND fin > :inicio)"
                    ),
                    {
                        "profesional_id": profesional.id,
                        "inicio": inicio,
                        "fin": fin,
                    },
                ).scalar()
                if ocupado:
                    continue
                cita_id = conn.execute(
                    text(
                        "INSERT INTO citas (profesional_id, paciente, telefono, especialidad,"
                        " inicio, fin) VALUES (:profesional_id, :paciente, :telefono,"
                        " :especialidad, :inicio, :fin) RETURNING id"
                    ),
                    {
                        "profesional_id": profesional.id,
                        "paciente": paciente,
                        "telefono": telefono,
                        "especialidad": especialidad,
                        "inicio": inicio,
                        "fin": fin,
                    },
                ).scalar_one()
                return cast(int, cita_id), profesional
        return None

    def obtener_cita(self, cita_id: int) -> Cita | None:
        with self.engine.connect() as conn:
            fila = (
                conn.execute(
                    text(
                        "SELECT id, profesional_id, paciente, telefono, especialidad,"
                        " inicio, fin, estado FROM citas WHERE id = :id"
                    ),
                    {"id": cita_id},
                )
                .mappings()
                .first()
            )
        return Cita(**fila) if fila is not None else None

    def cancelar_cita(self, cita_id: int) -> None:
        with self.engine.begin() as conn:
            conn.execute(
                text("UPDATE citas SET estado = 'cancelada' WHERE id = :id"),
                {"id": cita_id},
            )

    def historial(self, telefono: str) -> list[dict[str, object]]:
        with self.engine.connect() as conn:
            filas = conn.execute(
                text(
                    "SELECT c.id, p.nombre AS profesional, c.especialidad,"
                    " c.inicio, c.fin, c.estado FROM citas AS c"
                    " JOIN profesionales AS p ON p.id = c.profesional_id"
                    " WHERE c.telefono = :telefono ORDER BY c.inicio"
                ),
                {"telefono": telefono},
            ).mappings()
            resultado = []
            for fila in filas:
                item = dict(fila)
                item["inicio"] = cast(datetime, item["inicio"]).isoformat()
                item["fin"] = cast(datetime, item["fin"]).isoformat()
                resultado.append(item)
        return resultado


def crear_engine_desde_entorno() -> Engine:
    import os

    url = os.environ.get(
        "DATABASE_URL",
        "postgresql+psycopg://reservasalud:reservasalud@localhost:15432/reservasalud",
    )
    return create_engine(url)
