[English](README.en.md) · **Español**

![PipelineForge — Pipelines más inteligentes. Menos gasto. Entregas más rápidas.](docs/assets/branding/banner.es.svg)

![Hechos del proyecto](docs/assets/branding/badges.svg)

# PipelineForge

**Build smarter pipelines. Spend less. Ship faster.**

PipelineForge ayuda a equipos de ingeniería a entender sus pipelines de CI/CD antes de cambiar infraestructura o quitar controles. Inspecciona localmente GitHub Actions, relaciona hallazgos con evidencia, estima escenarios de costo y genera propuestas revisables.

Está pensado para desarrolladores, arquitectos de software, DevOps Engineers, IT Managers, AI Engineers y reclutadores técnicos que necesitan decisiones explicables sobre costo, seguridad y velocidad de entrega.

> **Privacidad y alcance:** el análisis es local, estático y de solo lectura sobre el repositorio objetivo. No ejecuta workflows, no cambia archivos del objetivo y no aplica propuestas. Los datos de ejemplo son sintéticos; los costos son estimaciones o simulaciones, nunca facturas ni ahorros observados.

## Navegación

[Qué resuelve](#qué-problema-resuelve) · [Demostración](#demostración) · [Cómo funciona](#cómo-funciona) · [Instalación](#instalación) · [CLI](#cli) · [Agentes](#uso-con-agentes) · [Costos](#costos-y-estrategias) · [Seguridad](#seguridad-y-privacidad) · [Metodología](#metodología-spec-driven-development) · [Limitaciones](#limitaciones)

## Qué problema resuelve

Los pipelines lentos o sobredimensionados consumen minutos, capacidad de ingeniería y tiempo de espera. Reducir costos a ciegas puede quitar verificaciones necesarias o enviar código no confiable a runners persistentes.

PipelineForge hace visibles los trade-offs antes de actuar:

- Inventaría señales locales y flujos de GitHub Actions sin correrlos.
- Explica cada hallazgo con ubicación, evidencia, severidad, confianza, impacto y trade-offs.
- Distingue hechos, inferencias, recomendaciones, datos observados, estimados y simulados.
- Compara runners cloud, propios e híbridos sin tratar entradas desconocidas como cero.
- Genera JSON, un dashboard offline y propuestas YAML que requieren revisión humana.

### Enfoque

![Arquitectura de PipelineForge](docs/assets/diagrams/architecture.svg)

## Demostración

El dashboard se genera desde el reporte JSON del mismo análisis. Estas vistas usan el fixture sintético incluido en el repositorio; no son datos de clientes ni resultados de ahorro real.

![Resumen ejecutivo del dashboard](docs/assets/screenshots/01-executive-summary.png)

[Ver el dashboard offline](examples/demo-dashboard.html) · [Ver el reporte sintético](examples/demo-report.json) · [Ver el GIF del simulador](docs/assets/demo/budget-simulator.gif)

Más vistas: [costos](docs/assets/screenshots/02-cost-analysis.png) · [hallazgos](docs/assets/screenshots/03-optimization-findings.png) · [seguridad](docs/assets/screenshots/04-security-findings.png) · [simulador](docs/assets/screenshots/05-budget-simulator.png) · [estrategias](docs/assets/screenshots/06-infrastructure-comparison.png) · [propuesta](docs/assets/screenshots/07-pipeline-proposal.png) · [móvil](docs/assets/screenshots/08-mobile-dashboard.png).

## Cómo funciona

![Flujo de auditoría](docs/assets/diagrams/audit-flow.svg)

1. **Discovery:** identifica workflows, señales de stack y tests dentro del root local.
2. **Auditoría:** aplica reglas deterministas a YAML de GitHub Actions; la entrada se trata como no confiable.
3. **Costos:** calcula con inputs declarados y snapshot fechado. Uso de cuenta, cuotas y costos faltantes permanecen desconocidos.
4. **Diseño:** produce recomendaciones y una propuesta revisable; no escribe en el repositorio inspeccionado.
5. **Revisión humana:** el equipo decide qué cambiar y conserva verificaciones críticas.

![Límite de solo lectura](docs/assets/diagrams/read-only-security.svg)

## Arquitectura

Un paquete local, una implementación de reglas y tres comandos. La Agent Skill es una interfaz de instrucciones para la CLI; no mantiene una segunda lógica.

- Python 3.11+ y `argparse` para la CLI.
- PyYAML 6.0.4 con loader seguro para analizar YAML.
- JSON como modelo común de resultados.
- HTML, CSS y JavaScript nativos para el dashboard offline.
- Sin backend, base de datos, contenedor obligatorio, CDN o servicio permanente.

Consulta el [diagrama](docs/assets/diagrams/architecture.svg) y la [decisión arquitectónica](docs/architecture/overview.md).

## Instalación

Desde un checkout local de PipelineForge, Python 3.11 o superior y `pip`:

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install .
pipelineforge --help
```

En Windows PowerShell, activa con `\.venv\Scripts\Activate.ps1`. La instalación no instala runners ni servicios.

## CLI

### Analizar y crear reportes fuera del objetivo

```sh
pipelineforge analyze /ruta/al/proyecto \
  --json-out /tmp/pipelineforge-report.json \
  --html-out /tmp/pipelineforge-dashboard.html
```

### Modelar un escenario explícito

```sh
pipelineforge analyze /ruta/al/proyecto \
  --runs-per-month 120 \
  --minutes-per-job 8.4 \
  --jobs-per-run 4 \
  --runner ubuntu-latest \
  --visibility private \
  --monthly-budget-usd 25 \
  --json-out /tmp/pipelineforge-scenario.json
```

Los números anteriores son parámetros de ejemplo, no mediciones de un repositorio real.

### Crear y revisar una propuesta

```sh
pipelineforge propose /ruta/al/proyecto --output /tmp/ci-proposal.yml
pipelineforge verify /tmp/pipelineforge-report.json
```

Las propuestas no se aplican. Revisa runtimes, comandos y política del proyecto antes de usarlas.

## Uso con agentes

El contenido canónico está en [`skills/pipelineforge/SKILL.md`](skills/pipelineforge/SKILL.md). Ambos agentes deben usar la misma CLI instalada:

- **Codex:** copia la skill a `.agents/skills/pipelineforge/` en el proyecto o a tu directorio de skills personal.
- **Claude Code:** copia la skill a `.claude/skills/pipelineforge/` en el proyecto o a tu directorio de skills personal.

Ejemplo de solicitud: “Audita este repositorio local con PipelineForge. No ejecutes su código; separa hechos, inferencias y estimaciones, y escribe los reportes fuera del repositorio.”

El formato y el flujo compartido están documentados; la detección empírica en instalaciones específicas de Codex y Claude Code no se ha comprobado. Consulta [`docs/examples/prompts.es.md`](docs/examples/prompts.es.md) para más prompts.

## Costos y estrategias

El motor conserva separados costo observado, estimado y simulado. Para estimar necesita volumen, minutos por job, jobs por ejecución, runner, visibilidad, saldo incluido y, si corresponde, almacenamiento y tiempo de ingeniería. Si faltan datos, devuelve `unknown` o `null`.

![Comparación de estrategias de infraestructura](docs/assets/diagrams/infrastructure-strategies.svg)

| Estrategia | Ventaja | Costos y riesgos a revisar |
|---|---|---|
| Cloud-hosted | Baja carga operativa; escala por demanda | Cuotas, colas, tarifas de runner y costo de almacenamiento |
| Self-hosted | Control sobre capacidad y entorno | Hardware, electricidad, mantenimiento, aislamiento, disponibilidad e incidentes |
| Híbrida | Enruta cargas por confianza y demanda | Requiere reglas de elegibilidad, capacidad segura y datos para dividir el costo |

Las tarifas son snapshots fechados; el saldo incluido depende de la cuenta. No se prometen ahorros. Consulta [benchmark y fuentes](docs/research/benchmark-and-pricing.md) y el [snapshot de tarifas](src/pipelineforge/data/pricing/github-actions-2026-12.json).

## Casos de uso

- Auditar permisos amplios, eventos de pull request y jobs en runners propios.
- Identificar pruebas redundantes o falta de filtros mediante reglas con evidencia.
- Probar escenarios de presupuesto sin confundir simulación con uso real.
- Comparar runners hosted, self-hosted e híbridos con inputs explícitos.
- Preparar una propuesta CI para revisión de ingeniería y seguridad.
- Presentar una auditoría reproducible como caso técnico de arquitectura y DevOps.

Los [prompts listos para usar](docs/examples/prompts.es.md) y el [caso técnico](docs/case-study.es.md) detallan ejemplos y límites.

## Seguridad y privacidad

- No se ejecuta el código, tests, shell ni workflows del repositorio objetivo.
- Las rutas se confinan al root; el analizador no escribe en ese root.
- Los reportes y propuestas van a una ruta de salida distinta.
- El dashboard escapa contenido del repositorio y no carga recursos externos.
- Acceso a métricas de GitHub requiere `--github-metrics` y autorización explícita de `gh`.
- Una inspección estática no demuestra el comportamiento en runtime ni garantiza que un pipeline sea seguro.

## Metodología Spec-Driven Development

El trabajo utiliza SpecForge Core v0.1.0 y CACCP para enlazar requisitos, especificaciones, criterios, tareas, tests, evidencia, reviews y transiciones. G0/G1 preparan el alcance; G2 gobierna actividades específicas; G3 evalúa cierre. La evaluación no concede permisos ni sustituye aprobación humana.

La implementación se limitó al MVP aprobado. El estado y los gates se documentan en [`docs/operations/`](docs/operations/) y la secuencia en [roadmap y alcance](docs/planning/sprint-000.md). El cierre de los sprints depende de la evidencia y revisiones canónicas vigentes.

## Roadmap

| Etapa | Contenido |
|---|---|
| S000 · Discovery & Architecture | Descubrimiento, decisiones, riesgos, alcance y criterios |
| S001 · Functional MVP | Núcleo local, auditoría Actions, costos, propuestas, CLI, JSON, dashboard y skill |
| S002 · Validation, Portfolio & Release | Validación restante, portafolio y decisión de release; sujeto a autorización y gates |

No hay release publicado ni badge de build/cobertura. Ver [estado de validación](docs/operations/sprint-001-validation.md).
La preparación de v0.1.0 está resumida en [`CHANGELOG.md`](CHANGELOG.md), las [release notes en borrador](docs/releases/v0.1.0.md) y el [checklist de publicación](docs/operations/release-checklist.md).

## Limitaciones

- GitHub Actions es el único proveedor auditado de forma nativa en v0.1.0.
- YAML merge keys se detectan pero no se expanden; el análisis estático no reproduce toda la semántica de GitHub.
- Runner larger, cuotas específicas, tarifas de almacenamiento, historial de uso y costo operativo requieren fuentes o inputs adicionales.
- Los runners propios quedan `unknown` sin datos de operación e aislamiento.
- Las propuestas requieren selección humana de runtime y comandos del proyecto.
- La integración/discovery de la skill depende de la instalación local de cada agente y no se certifica aquí.
- No se incluyen ahorros reales cuantificados ni resultados de producción.

## Autor

**Salvador Martínez Andrade** · Maginova Lab · GitHub [@SalvadorAndrade](https://github.com/SalvadorAndrade) · [LinkedIn](https://www.linkedin.com/in/salvador-martinez-andrade-473836145/)

PipelineForge refleja un enfoque de arquitectura de software, infraestructura tecnológica, automatización, integración de IA, gestión de proyectos y optimización operativa. El [caso técnico](docs/case-study.es.md) describe las decisiones y la evidencia sin atribuir resultados empresariales no medidos.
Consulta el [perfil profesional](docs/author-profile.md) para las áreas de arquitectura, infraestructura, DevOps, FinOps, automatización, AI Engineering y Spec-Driven Development.

## Licencia

MIT. Consulta [`LICENSE`](LICENSE).
