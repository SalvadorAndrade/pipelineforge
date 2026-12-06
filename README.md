# PipelineForge

**Build smarter pipelines. Spend less. Ship faster.**

PipelineForge es una Agent Skill y herramienta local para descubrir, auditar, diseñar y optimizar CI/CD según presupuesto, infraestructura, seguridad, calidad y rendimiento. El alcance inicial cubre auditoría estática de GitHub Actions y runners administrados o propios.

La herramienta es de solo lectura sobre los repositorios analizados. Distingue evidencia, inferencias, recomendaciones y datos observados, estimados o simulados. v0.1.0 genera propuestas revisables y nunca las aplica.

El repositorio es público intencionalmente. El roadmap tiene tres sprints: S000 Discovery & Architecture, S001 Functional MVP y S002 Validation, Portfolio & Release. S001 está autorizado en una rama separada; S002 no ha iniciado.

Autor: Salvador Martínez Andrade · Maginova Lab · MIT · objetivo v0.1.0

## Inicio local

Requiere Python 3.11+. Desde este repositorio, instala el único paquete de runtime fijado y analiza un proyecto local:

```sh
python -m pip install .
pipelineforge analyze /ruta/al/repositorio --json-out /ruta/fuera/del/repositorio/reporte.json --html-out /ruta/fuera/del/repositorio/reporte.html
```

El análisis estático no ejecuta código del objetivo ni escribe allí. El HTML funciona offline. Métricas requieren `--github-metrics` explícito y acceso autorizado de `gh`. Para generar un workflow revisable: `pipelineforge propose /ruta/al/repositorio --output /ruta/fuera/del/repositorio/ci-proposal.yml`; no se aplica automáticamente.

Las tarifas del ejemplo se guardan en [`github-actions-2026-12.json`](src/pipelineforge/data/pricing/github-actions-2026-12.json) con origen y fecha. Son inputs orientativos, no una factura; cuotas y almacenamiento de una cuenta específica quedan desconocidos.

Consulte [Discovery y roadmap](docs/planning/sprint-000.md), [arquitectura](docs/architecture/overview.md) y [benchmark y fuentes](docs/research/benchmark-and-pricing.md).
