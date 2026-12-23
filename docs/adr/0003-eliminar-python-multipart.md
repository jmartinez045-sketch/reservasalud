# ADR-0003: Eliminar python-multipart de las dependencias

- **Estado:** Aceptada
- **Fecha:** 2026-12-23
- **Contexto:** Trivy bloquea `requirements.txt` por vulnerabilidades altas/críticas en `python-multipart==0.0.17`. Una auditoría sobre `src/` confirma que ningún módulo importa `multipart`, `Form` ni `UploadFile`, y `pip show` muestra que ningún paquete depende de ella.
- **Opciones consideradas:**
  1. Actualizar `python-multipart` a una versión parcheada.
  2. Eliminar `python-multipart` de `requirements.in` y regenerar `requirements.txt` (ya que la subida de justificantes médicos está aplazada).
  3. Aceptar el riesgo temporalmente en Trivy.
- **Decisión:** Opción 2 — eliminar `python-multipart` y regenerar el lockfile.
- **Consecuencias:** Se reduce la superficie de ataque y se desbloquea G1 (Trivy). Si en el futuro se implementa la subida de justificantes médicos, se reintroducirá auditando su versión y con pruebas.
