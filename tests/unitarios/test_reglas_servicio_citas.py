"""Pruebas unitarias rápidas y deterministas (sin Docker ni SMTP)."""

from datetime import datetime, timedelta
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from citas_api.servicio_citas import (
    _validar_cancelacion,
    normalizar_telefono,
    validar_y_calcular_fin,
)


def test_normalizar_telefono_limpia_espacios_y_rechaza_cortos():
    assert normalizar_telefono(" +34 600 111 222 ") == "+34600111222"
    with pytest.raises(HTTPException) as exc:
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


def test_validar_cancelacion_regla_24_horas():
    ahora = datetime(2026, 12, 23, 10, 0, 0)
    fila_cerca = SimpleNamespace(
        estado="activa",
        inicio=ahora + timedelta(hours=23, minutes=59),
    )
    with pytest.raises(HTTPException) as exc:
        _validar_cancelacion(fila_cerca, ahora)
    assert exc.value.status_code == 409

    fila_ok = SimpleNamespace(
        estado="activa",
        inicio=ahora + timedelta(hours=24, minutes=1),
    )
    _validar_cancelacion(fila_ok, ahora)
