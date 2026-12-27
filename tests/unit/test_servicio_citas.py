"""Pruebas del caso de uso con dobles deterministas."""

from datetime import datetime, timedelta

import pytest

from citas_api.aplicacion.servicio_citas import ServicioCitas
from citas_api.dominio.excepciones import ErrorDominio
from tests.unit.dobles import NotificadorFalso, RepositorioEnMemoria

AHORA = datetime(2026, 12, 21, 8, 0)
INICIO = datetime(2026, 12, 28, 10, 0)


def crear_servicio() -> tuple[ServicioCitas, RepositorioEnMemoria, NotificadorFalso]:
    repositorio = RepositorioEnMemoria()
    notificador = NotificadorFalso()
    servicio = ServicioCitas(repositorio, notificador, reloj=lambda: AHORA)
    return servicio, repositorio, notificador


def datos_reserva() -> dict[str, str]:
    return {
        "paciente": "Ana",
        "telefono": "+34 600 000 111",
        "especialidad": "cardiologia",
        "inicio": INICIO.isoformat(),
    }


def test_reservar_persiste_y_notifica():
    servicio, repositorio, notificador = crear_servicio()

    resultado = servicio.reservar(datos_reserva())

    assert resultado["id"] == 1
    assert resultado["fin"] == "2026-12-28T10:45:00"
    assert repositorio.citas[1].telefono == "+34600000111"
    assert len(notificador.mensajes) == 1
    assert notificador.mensajes[0][1] == "Cita confirmada"


def test_reservar_rechaza_si_no_hay_profesionales():
    servicio, repositorio, _ = crear_servicio()
    repositorio.profesionales = []

    with pytest.raises(ErrorDominio) as exc:
        servicio.reservar(datos_reserva())

    assert exc.value.status_code == 409


@pytest.mark.parametrize(
    ("desplazamiento_minutos", "debe_solapar"),
    [(30, True), (45, False)],
)
def test_asignacion_respeta_intervalos_de_citas(desplazamiento_minutos: int, debe_solapar: bool):
    servicio, repositorio, _ = crear_servicio()
    repositorio.profesionales = [
        profesional
        for profesional in repositorio.profesionales
        if profesional.especialidad == "cardiologia"
    ][:1]
    servicio.reservar(datos_reserva())
    segunda_reserva = {
        **datos_reserva(),
        "inicio": (INICIO + timedelta(minutes=desplazamiento_minutos)).isoformat(),
    }

    if debe_solapar:
        with pytest.raises(ErrorDominio) as exc:
            servicio.reservar(segunda_reserva)
        assert exc.value.status_code == 409
    else:
        assert servicio.reservar(segunda_reserva)["id"] == 2


def test_cancelar_actualiza_estado_y_notifica():
    servicio, repositorio, notificador = crear_servicio()
    resultado = servicio.reservar(datos_reserva())
    notificador.mensajes.clear()

    servicio.cancelar(int(resultado["id"]))

    assert repositorio.citas[1].estado == "cancelada"
    assert notificador.mensajes[0][1] == "Cita cancelada"


def test_historial_filtra_por_telefono_normalizado():
    servicio, _, _ = crear_servicio()
    servicio.reservar(datos_reserva())

    resultado = servicio.historial("+34 600 000 111")

    assert len(resultado) == 1
    assert resultado[0]["id"] == 1
