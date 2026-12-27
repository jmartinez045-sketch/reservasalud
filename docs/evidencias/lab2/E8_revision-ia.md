Herramienta: AI assistant using Copilot SDK in VS Code; fecha: 2026-12-27; revisión en un chat.

1. `issue (blocking)` — `src/citas_api/servicio_citas.py:98-126`. Gravedad: alta. `ServicioCitas.__init__` decide configuración, crea engine y notificador y puede crear el esquema; la clase también implementa reglas, consultas y notificaciones. Incumple SRP y dificulta aislar la lógica. Propuesta: separar casos de uso, puertos y adaptadores, e inyectar recursos creados en el ciclo de vida de la aplicación.

2. `issue (blocking)` — `src/citas_api/servicio_citas.py:160-183`. Gravedad: alta. La disponibilidad compara solo `inicio` exacto, aunque el servicio calcula `fin`. Dos citas de cardiología que empiezan con 15 minutos de diferencia pueden solaparse porque duran 45 minutos. Propuesta: comprobar intersección de intervalos y añadir una prueba de solapamiento.

3. `issue (blocking)` — `src/citas_api/servicio_citas.py:160-183`. Gravedad: alta. El `COUNT` seguido del `INSERT` no impide que dos transacciones concurrentes observen cero citas y asignen el mismo profesional y horario. Propuesta: proteger la invariante en persistencia con una restricción o estrategia de bloqueo y probar dos reservas concurrentes.

4. `issue (non-blocking)` — `src/citas_api/servicio_citas.py:40,63,111`. Gravedad: media. `datetime.fromisoformat` acepta fechas con offset, mientras que el reloj por defecto usa `datetime.now()` sin zona; comparar ambos valores puede lanzar `TypeError`. Propuesta: rechazar fechas con zona o normalizar entrada y reloj a UTC; añadir una prueba que fije la política.

5. `suggestion (non-blocking)` — `src/citas_api/servicio_citas.py:169-192`. Gravedad: media. La transacción confirma la cita antes de enviar el SMS. Si SMTP falla, el cliente puede recibir un error aunque la cita ya exista, y un reintento puede duplicarla. Propuesta: usar una outbox transaccional o definir y probar reintentos e idempotencia.

6. `suggestion (non-blocking)` — `src/citas_api/servicio_citas.py:29-36,222-229`. Gravedad: baja. La reserva valida el teléfono con `normalizar_telefono`, pero el historial solo elimina espacios. Formatos equivalentes pueden no encontrar las citas. Propuesta: compartir una única normalización y probar formatos equivalentes.

7. `thought (non-blocking)` — `src/citas_api/main.py:9` y `src/citas_api/servicio_citas.py:98-126`. Gravedad: baja. Crear el servicio al importar `main.py` provoca inicialización de recursos y potencial acceso al esquema durante la importación. Puede ser aceptable para esta aplicación pequeña, pero reduce el aislamiento de pruebas. Propuesta: considerar inicialización explícita mediante lifespan/dependencias.

8. `suggestion (non-blocking)` — `tests/unitarios/test_reglas_servicio_citas.py` y `src/citas_api/servicio_citas.py:149-230`. Gravedad: baja. Las pruebas unitarias cubren funciones de reglas, pero no ejercitan `ServicioCitas` con dobles ni cubren fallos SMTP, solapamientos o fechas con zona. Propuesta: añadir pruebas unitarias del servicio con engine/notificador falsos y fijar las respuestas esperadas para esos fallos.

Control positivo observado: `historial` usa parámetros SQL en `src/citas_api/servicio_citas.py:226-230`; la prueba de regresión E7b pasó.
