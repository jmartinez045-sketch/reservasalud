"""Casos de uso para reservar, cancelar y consultar citas."""

from collections.abc import Callable, Mapping
from datetime import datetime
from typing import Any

from citas_api.aplicacion.puertos import Notificador, RepositorioCitas
from citas_api.dominio.excepciones import ErrorDominio
from citas_api.dominio.reglas import validar_cancelacion, validar_y_calcular_fin

Reloj = Callable[[], datetime]


class ServicioCitas:
    def __init__(
        self,
        repositorio: RepositorioCitas,
        notificador: Notificador,
        reloj: Reloj = datetime.now,
    ) -> None:
        self.repositorio = repositorio
        self.notificador = notificador
        self.reloj = reloj
        self.repositorio.inicializar()

    def reservar(self, datos: Mapping[str, Any]) -> dict[str, object]:
        especialidad, telefono, inicio, fin = validar_y_calcular_fin(datos, self.reloj())
        reserva = self.repositorio.reservar_cita(
            especialidad, datos["paciente"], telefono, inicio, fin
        )
        if reserva is None:
            raise ErrorDominio(409, "No hay profesionales libres")
        cita_id, elegido = reserva
        destinatario = telefono.lstrip("+") + "@sms.reservasalud.test"
        cuerpo = (
            f"ReservaSalud: cita de {especialidad} el {inicio.strftime('%d/%m/%Y')}"
            f" a las {inicio.strftime('%H:%M')} con {elegido.nombre}. Ref. {cita_id}"
        )
        self.notificador.enviar(destinatario, "Cita confirmada", cuerpo)
        return {
            "id": cita_id,
            "profesional": elegido.nombre,
            "especialidad": especialidad,
            "inicio": inicio.isoformat(),
            "fin": fin.isoformat(),
        }

    def cancelar(self, cita_id: int) -> None:
        cita = self.repositorio.obtener_cita(cita_id)
        validar_cancelacion(cita, self.reloj())
        self.repositorio.cancelar_cita(cita_id)

        destinatario = cita.telefono.lstrip("+") + "@sms.reservasalud.test"
        cuerpo = (
            f"ReservaSalud: se ha cancelado su cita de {cita.especialidad} del"
            f" {cita.inicio.strftime('%d/%m/%Y')} a las {cita.inicio.strftime('%H:%M')}."
            f" Ref. {cita_id}"
        )
        self.notificador.enviar(destinatario, "Cita cancelada", cuerpo)

    def historial(self, telefono: str) -> list[Mapping[str, object]]:
        return self.repositorio.historial(telefono.replace(" ", ""))
