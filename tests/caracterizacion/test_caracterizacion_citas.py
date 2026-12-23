"""Pruebas de caracterización adicionales: fijan el comportamiento heredado actual."""

from datetime import datetime, timedelta

from tests.caracterizacion.conftest import dia_laborable, solicitud


def test_reservar_cardiologia_duracion_45_min_y_sms(cliente, buzon_sms):
    inicio = dia_laborable(hora=11)

    r = cliente.post(
        "/citas",
        json=solicitud(especialidad="cardiologia", inicio=inicio.isoformat()),
    )

    assert r.status_code == 201
    cuerpo = r.json()
    assert cuerpo["especialidad"] == "cardiologia"
    assert cuerpo["profesional"] == "Dra. Lucía Ferrer"
    assert cuerpo["inicio"] == inicio.isoformat()
    assert cuerpo["fin"] == (inicio + timedelta(minutes=45)).isoformat()

    sms = buzon_sms.mensajes()
    assert len(sms) == 1
    assert sms[0]["asunto"] == "Cita confirmada"


def test_reservar_rechaza_fin_de_semana_y_telefono_invalido(cliente):
    inicio = dia_laborable(hora=10)
    dias_hasta_sabado = (5 - inicio.weekday()) % 7
    sabado = (inicio + timedelta(days=dias_hasta_sabado)).replace(
        hour=10, minute=0, second=0, microsecond=0
    )

    r_finde = cliente.post("/citas", json=solicitud(inicio=sabado.isoformat()))
    assert r_finde.status_code == 422

    r_tel = cliente.post("/citas", json=solicitud(telefono="123"))
    assert r_tel.status_code == 422


def test_reservar_llena_franja_y_devuelve_409_cuando_no_hay_libres(cliente):
    inicio = dia_laborable(hora=12)

    # Hay 2 profesionales de dermatología en el catálogo inicial
    for i in range(2):
        r = cliente.post(
            "/citas",
            json=solicitud(
                paciente=f"Paciente {i}",
                telefono=f"+3460011122{i}",
                inicio=inicio.isoformat(),
            ),
        )
        assert r.status_code == 201

    r_extra = cliente.post(
        "/citas",
        json=solicitud(
            paciente="Paciente Extra",
            telefono="+34600111229",
            inicio=inicio.isoformat(),
        ),
    )
    assert r_extra.status_code == 409


def test_historial_por_telefono_y_comportamiento_heredado_inyeccion(cliente):
    inicio = dia_laborable(hora=9)
    telefono = "+34600555666"

    r_alta = cliente.post(
        "/citas",
        json=solicitud(telefono=telefono, inicio=inicio.isoformat()),
    )
    assert r_alta.status_code == 201

    r_hist = cliente.get(f"/pacientes/{telefono}/citas")
    assert r_hist.status_code == 200
    citas = r_hist.json()
    assert len(citas) == 1
    assert citas[0]["estado"] == "activa"

    # Caracterización del fallo heredado: devuelve datos sin filtrar por paciente
    r_sqli = cliente.get("/pacientes/x'%20OR%20'1'='1/citas")
    assert r_sqli.status_code == 200
    assert len(r_sqli.json()) >= 1


def test_cancelar_cita_valida_envia_sms_y_rechaza_repetir(cliente, buzon_sms):
    inicio = dia_laborable(dias_vista=10, hora=10)
    r_alta = cliente.post("/citas", json=solicitud(inicio=inicio.isoformat()))
    assert r_alta.status_code == 201
    cita_id = r_alta.json()["id"]
    buzon_sms.limpiar()

    r_cancel = cliente.delete(f"/citas/{cita_id}")
    assert r_cancel.status_code == 204

    sms = buzon_sms.mensajes()
    assert len(sms) == 1
    assert sms[0]["asunto"] == "Cita cancelada"

    r_repetida = cliente.delete(f"/citas/{cita_id}")
    assert r_repetida.status_code == 409


def test_cancelar_inexistente_devuelve_404(cliente):
    r = cliente.delete("/citas/999999")
    assert r.status_code == 404