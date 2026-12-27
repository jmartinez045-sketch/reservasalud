"""Pruebas unitarias rápidas y deterministas (sin Docker ni SMTP)."""

from datetime import UTC, datetime, timedelta

import pytest

from citas_api.dominio.excepciones import ErrorDominio
from citas_api.dominio.modelos import Cita
from citas_api.dominio.reglas import (
    normalizar_telefono,
    validar_cancelacion,
    validar_y_calcular_fin,
)


def test_normalizar_telefono_limpia_espacios_y_rechaza_cortos():
    assert normalizar_telefono(" +34 600 111 222 ") == "+34600111222"
    with pytest.raises(ErrorDominio) as exc:
        normalizar_telefono("12345")
    assert exc.value.status_code == 422


def test_validar_y_calcular_fin_cardiologia_45_min():
    ahora = datetime(2026, 12, 23, 9, 0, 0)
    inicio = datetime(2026, 12, 24, 10, 15, 0)
    esp, tel, dt_ini, dt_fin = validar_y_calcular_fin(
        {
            "paciente": "Ana",
            "telefono": "+34 600 000 111",
            "especialidad": "cardiologia",
            "inicio": inicio.isoformat(),
        },
        ahora,
    )
    assert esp == "cardiologia"
    assert tel == "+34600000111"
    assert dt_ini == inicio
    assert dt_fin == inicio + timedelta(minutes=45)


def test_validar_fecha_con_zona_horaria_devuelve_422():
    ahora = datetime(2026, 12, 23, 9, 0, 0)
    datos = {
        "paciente": "Ana",
        "telefono": "+34 600 000 111",
        "especialidad": "cardiologia",
        "inicio": datetime(2026, 12, 24, 10, 15, tzinfo=UTC).isoformat(),
    }

    with pytest.raises(ErrorDominio) as exc:
        validar_y_calcular_fin(datos, ahora)

    assert exc.value.status_code == 422


def test_validar_cancelacion_regla_24_horas():
    ahora = datetime(2026, 12, 23, 10, 0, 0)
    inicio_cercano = ahora + timedelta(hours=23, minutes=59)
    cita_cercana = Cita(
        id=1,
        profesional_id=1,
        paciente="Ana",
        telefono="+34600000111",
        especialidad="cardiologia",
        inicio=inicio_cercano,
        fin=inicio_cercano + timedelta(minutes=45),
        estado="activa",
    )
    with pytest.raises(ErrorDominio) as exc:
        validar_cancelacion(cita_cercana, ahora)
    assert exc.value.status_code == 409

    cita_valida = Cita(
        id=2,
        profesional_id=1,
        paciente="Ana",
        telefono="+34600000111",
        especialidad="cardiologia",
        inicio=ahora + timedelta(hours=24, minutes=1),
        fin=ahora + timedelta(hours=24, minutes=46),
        estado="activa",
    )
    validar_cancelacion(cita_valida, ahora)
