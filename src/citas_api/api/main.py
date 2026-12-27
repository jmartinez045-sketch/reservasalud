"""Composición de la aplicación y endpoints HTTP."""

from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from citas_api.adaptadores.notificacion import NotificadorSMTP
from citas_api.adaptadores.persistencia import RepositorioSQLAlchemy, crear_engine_desde_entorno
from citas_api.aplicacion.servicio_citas import ServicioCitas
from citas_api.dominio.excepciones import ErrorDominio
from citas_api.dominio.reglas import DURACIONES

app = FastAPI(title="ReservaSalud · citas-api", version="0.9.0")


class SolicitudCita(BaseModel):
    paciente: str
    telefono: str
    especialidad: str
    inicio: str


def crear_servicio() -> ServicioCitas:
    repositorio = RepositorioSQLAlchemy(crear_engine_desde_entorno())
    return ServicioCitas(repositorio, NotificadorSMTP())


servicio = crear_servicio()


@app.exception_handler(ErrorDominio)
async def manejar_error_dominio(_: Request, exc: ErrorDominio) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
    )


@app.get("/salud")
def salud() -> dict[str, str]:
    return {"estado": "ok"}


@app.get("/especialidades")
def especialidades() -> list[dict[str, str | int]]:
    return [
        {"especialidad": especialidad, "duracion_min": duracion}
        for especialidad, duracion in DURACIONES.items()
    ]


@app.post("/citas", status_code=201)
def reservar(solicitud: SolicitudCita) -> dict[str, object]:
    return servicio.reservar(solicitud.model_dump())


@app.delete("/citas/{cita_id}", status_code=204)
def cancelar(cita_id: int) -> Response:
    servicio.cancelar(cita_id)
    return Response(status_code=204)


@app.get("/pacientes/{telefono}/citas")
def historial(telefono: str) -> list[dict[str, object]]:
    return servicio.historial(telefono)
