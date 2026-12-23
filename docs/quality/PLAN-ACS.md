# Plan de Aseguramiento de Calidad (ACS) — v0.1 / v1.0.0

- **RC-1 (Calidad estática y estilo):** 0 errores en Ruff, Semgrep y pre-commit.
- **RC-2 (Dependencias):** 0 vulnerabilidades HIGH/CRITICAL sin resolver en Trivy.
- **RC-3 (Arquitectura):** Contratos de `import-linter` cumplidos (`0 broken`).
- **RC-4 (Cobertura y pruebas):** Suite de `pytest` en verde en CI.
- **Operación:** Trabajo individual con bypass explícito de aprobaciones en `main` cuando aplica.
