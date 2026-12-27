# Plan de Aseguramiento de la Calidad · ReservaSalud · v0.1

| Versión | Fecha | Autor | Cambios |
|---|---|---|---|
| 0.0 | — | — | Plantilla |
| 0.1 | 2026-12-27 | Equipo ReservaSalud | Alcance, requisitos medibles, estándares, estrategia de pruebas, gates y riesgos del Lab 2 |

## 1. Propósito, alcance y contexto

ReservaSalud es una API educativa para reservar, consultar y cancelar citas médicas. Sus usuarios son pacientes y personal de la clínica. La disponibilidad, la asignación de profesional, la privacidad del historial y las notificaciones son funciones críticas.

Este plan define cómo se verifican la corrección, seguridad y mantenibilidad del código del repositorio. Los datos y servicios de desarrollo son sintéticos; no se deben introducir datos reales de pacientes. Los objetivos de esta versión son criterios propuestos para el proyecto, no resultados de producción.

### Requisitos de calidad medibles

| ID | Atributo | Criterio de aceptación | Verificación |
|---|---|---|---|
| RC-1 | Seguridad y confidencialidad | Una entrada de historial con sintaxis de inyección SQL no devuelve citas ajenas; las consultas con datos usan parámetros enlazados. | Prueba de regresión de historial y regla Semgrep propia en G1. |
| RC-2 | Mantenibilidad | Ruff no informa errores y ninguna función supera complejidad ciclomática 5. | `ruff check .` y `ruff check --select C901 --config 'lint.mccabe.max-complexity=5' src`. |
| RC-3 | Compatibilidad funcional | Todas las pruebas de caracterización pasan contra PostgreSQL y Mailpit; al menos 12 casos nombrados cubren los comportamientos acordados. | `pytest -m caracterizacion -q`. |
| RC-4 | Aislamiento arquitectónico | Los tres contratos de importación pasan; dominio y aplicación no importan frameworks ni infraestructura. | `lint-imports`. |
| RC-5 | Rendimiento de desarrollo | La suite unitaria se ejecuta sin Docker y su mediana es inferior a 100 ms en el equipo local medido. | Cinco ejecuciones de `scripts/medir_suites.sh`; registrar entorno y resultados en E10a. |

## 2. Marco normativo

- **RGPD:** el historial de citas puede revelar datos relativos a la salud, categoría especial de datos personales. Se aplican minimización, control de acceso y protección desde el diseño; el laboratorio usa datos sintéticos y no acredita cumplimiento legal de un sistema de producción.
- **NIS2 y ENS:** su aplicación depende del tipo de entidad, servicio y ámbito. No se afirma que sean obligatorios para este caso educativo; si la organización quedase dentro de su ámbito, se revisarán las obligaciones y controles aplicables.
- **Cyber Resilience Act (CRA):** su aplicabilidad depende de que el software y su distribución entren en el ámbito de producto con elementos digitales. Este repositorio académico no se presenta como producto comercial ni como evaluación de conformidad.
- **AI Act:** la API no incorpora actualmente un sistema de IA para decidir o recomendar tratamientos. El uso de IA para asistir en el desarrollo se declara por separado conforme a la política de la asignatura.

La aplicabilidad jurídica se debe confirmar con la organización responsable; este plan no es asesoramiento legal.

## 3. Organización y roles

| Rol | Responsabilidad |
|---|---|
| Mantenimiento del repositorio | Mantener código, dependencias, documentación y gates; CODEOWNERS identifica a quien debe revisar cambios. |
| Autor del cambio | Adjuntar pruebas y evidencias, explicar riesgos y responder a las revisiones. |
| Revisor | Comprobar comportamiento, seguridad, pruebas y cumplimiento de este plan antes de aprobar. |
| Responsable de producto | Aceptar cambios de comportamiento y priorizar riesgos de pacientes y operación. |

En el trabajo individual, una revisión propia no se considera una revisión independiente; las excepciones deben quedar indicadas en el PR.

## 4. Objetivos de calidad (SLI, SLO y presupuesto de error) · Lab 5

Pendiente de definición y medición en el Lab 5. No se atribuyen SLI, SLO ni disponibilidad de producción al entorno local de este laboratorio.

## 5. Estándares y Definition of Done

- Python 3.12; Ruff es la autoridad para lint y formato.
- Mantener reglas de negocio en dominio, casos de uso en aplicación y dependencias externas en adaptadores; la API traduce errores de aplicación a HTTP.
- Los cambios de comportamiento requieren pruebas; los cambios de arquitectura requieren `lint-imports`.
- No registrar ni versionar secretos o datos reales. No desactivar un gate para hacer pasar un cambio.
- Un cambio se considera listo cuando las pruebas pertinentes y los gates pasan, la documentación afectada está actualizada y existe revisión/aprobación conforme a las reglas del repositorio.

## 6. Estrategia de pruebas

- **Caracterización:** pruebas de API con PostgreSQL y Mailpit para fijar comportamiento observable; se ejecutan con `pytest -m caracterizacion -q`.
- **Unitarias:** reglas y casos de uso con dobles deterministas, sin Docker, red ni SMTP real; se ejecutan con `pytest -m "not caracterizacion" -q`.
- **Seguridad:** regresión de inyección SQL y análisis estático Semgrep; no se emplean datos clínicos reales.
- **Integración y CI:** PostgreSQL y Mailpit como servicios de prueba; cobertura se recoge en G1 y SonarQube la consume en G2.
- Las pruebas deben ser repetibles, aislar sus datos y no depender del orden de ejecución.

## 7. Quality Gates

| Gate | Cuándo | Criterio | Acción | Responsable/evidencia |
|---|---|---|---|---|
| G0 | Antes de cada commit local | Formato, Ruff, secretos y contratos locales pasan. | Bloqueante. | Autor; salida del hook en E12. |
| G1 | PR a `main` y push a `main` | Ruff, `lint-imports`, pruebas, Semgrep sin hallazgos bloqueantes y Trivy sin vulnerabilidades altas/críticas corregibles. | Bloqueante en CI. | Autor y workflow Calidad; E13/E14. |
| G2 | Tras G1 | SonarQube Cloud termina y el quality gate es verde. | Bloqueante en CI. | Workflow Calidad; E4 y ejecución enlazada al PR. |
| G3 | Revisión de cambios | Revisión aprobada y reglas de protección de rama aplicadas antes de integrar. | Bloqueante según ruleset disponible; no se presume que el servidor lo tenga activo. | CODEOWNERS/revisor; PR y checks. |

Los fallos de gates se corrigen o se documentan como excepción aprobada; no se ocultan ni se convierten en resultados verdes.

## 8. Seguridad y cadena de suministro

- Gitleaks examina cambios preparados; Semgrep aplica reglas generales y la regla propia contra SQL construido; Trivy analiza dependencias.
- Las consultas SQL reciben parámetros enlazados; la entrada se valida antes de persistirse.
- No usar credenciales reales en pruebas ni en evidencias. Rotar cualquier secreto real que se filtre.
- Prioridad de corrección: vulnerabilidades críticas/altas antes de integrar; las demás se registran y priorizan según impacto y exposición.
- Las dependencias y acciones de CI se fijan a versiones o SHA revisables; el lockfile se mantiene sincronizado con los manifiestos.

## 9. Despliegue y gestión de cambios · Lab 4

Pendiente del Lab 4. El Compose actual es un entorno local de desarrollo, no un procedimiento de despliegue de producción.

## 10. Observabilidad e incidentes · Lab 5

Pendiente del Lab 5. No almacenar teléfonos, historial clínico ni secretos en logs. La respuesta a incidentes y las métricas de producción se definirán cuando exista un entorno desplegado.

## 11. Fiabilidad y resiliencia · Lab 5

Pendiente del Lab 5. Los riesgos de concurrencia, fallos de notificación y recuperación de persistencia deben evaluarse antes de considerar el servicio listo para producción.

## 12. Métricas e informes

En el Lab 2 se registran resultados de pruebas, complejidad, análisis de dependencias y escaneos de seguridad en `docs/evidencias/lab2/`. Las mediciones locales incluyen equipo, número de ejecuciones y resultados; no se extrapolan a producción. Los SLI/SLO se definirán en el Lab 5.

## 13. Riesgos

| Riesgo | Impacto | Mitigación |
|---|---|---|
| Exposición de citas por inyección SQL o autorización insuficiente | Alto: divulgación de datos de salud. | Parámetros SQL, pruebas de regresión, revisión de acceso y Semgrep. |
| Solapamiento de reservas por concurrencia | Alto: doble asignación de profesional. | Probar intervalos y definir una garantía transaccional/constraint antes de producción. |
| Fallo SMTP tras persistir una reserva | Medio: el cliente recibe error aunque la cita exista. | Definir política de reintentos e idempotencia; evaluar outbox. |
| Cambio rompe comportamiento heredado | Medio: regresiones de API. | Suite de caracterización y revisión de diferencias. |
| Dependencia vulnerable o secreto filtrado | Alto según exposición. | Trivy, Gitleaks, actualización/rotación y gates bloqueantes. |

## 14. Mejora continua y revisión

Este plan se revisa en cada cambio que afecte a requisitos, arquitectura o gates y, como mínimo, al cierre de cada laboratorio. Las propuestas se registran mediante PR y la persona revisora comprueba criterios y evidencias. Los objetivos pendientes de los Labs 3–5 se completarán en esos laboratorios, sin declarar cumplidos criterios aún no medidos.
