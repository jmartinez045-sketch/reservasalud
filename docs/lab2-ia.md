He leído la política de uso de IA de la asignatura.

# Declaración de uso de IA · Lab 2 · E045

## Entrada 1

- **Herramienta:** Asistente de IA usando Copilot SDK en VS Code.
- **Prompt (literal, copiado tal cual):** «vale, perfecto, puedes completar el resto de ok del verificador?»
- **Código recibido (el fragmento, o la ruta del archivo donde está):** Refactor por capas en `src/citas_api/aplicacion/`, `src/citas_api/adaptadores/`, `src/citas_api/api/` y `src/citas_api/dominio/`; pruebas en `tests/unit/` y `tests/caracterizacion/`; borrador del plan en `docs/quality/PLAN-ACS.md`.
- **Dónde lo usé (parte, archivo o pregunta):** Cierre de las Partes D, E, G y H del Lab 2, incluido el verificador.
- **Propósito (para qué lo necesitaba):** Completar los faltantes estructurales del verificador y comprobar el comportamiento con pruebas y gates.
- **Qué hace (con mis palabras; línea a línea si es corto):** «se ha utilizado la ia como herramienta de auditoria para confirmar que las diferentes ejecuciones de la practica han sido correctas, sobre todo en la revision del apartado E8 y como complemento para la redaccion de la bitacora, siempre asegurando la comprension de la practica». En este cierre, además, la IA generó cambios de arquitectura, código de aplicación y pruebas; debo revisar y explicar esa parte con mis palabras antes de entregar.
- **Evidencia de ejecución:** `pytest -q` (25 pasaron); `pre-commit run --all-files` (hooks pasaron); `lint-imports` (3 contratos kept); Semgrep del proyecto (0 hallazgos). Las salidas están en `docs/evidencias/lab2/`.

<!--
Si usáis IA: borrad la línea «No he usado IA.» y copiad el bloque de abajo una vez por cada uso,
numerando las entradas (## Entrada 1, ## Entrada 2…). La entrada de ejemplo sin tocar no cuenta.
Los siete campos son obligatorios; si fue solo como tutor o para la ortografía, escribid
«no aplica» en «Código recibido» y en «Evidencia de ejecución».

## Entrada N

- **Herramienta:**
- **Prompt (literal, copiado tal cual):**
- **Código recibido (el fragmento, o la ruta del archivo donde está):**
- **Dónde lo usé (parte, archivo o pregunta):**
- **Propósito (para qué lo necesitaba):**
- **Qué hace (con mis palabras; línea a línea si es corto):**
- **Evidencia de ejecución:**
-->
