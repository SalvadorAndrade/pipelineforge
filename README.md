[English](README.en.md) · **Español**

![PipelineForge — Pipelines más inteligentes. Menos gasto. Entregas más rápidas.](docs/assets/branding/banner.es.svg)

![Hechos del proyecto](docs/assets/branding/badges.svg)

# PipelineForge

**Build smarter pipelines. Spend less. Ship faster.**

PipelineForge ayuda a equipos de ingeniería a entender sus pipelines de CI/CD antes de cambiar infraestructura o quitar controles. Inspecciona localmente GitHub Actions, relaciona hallazgos con evidencia, estima escenarios de costo y genera propuestas revisables.

Está pensado para desarrolladores, arquitectos de software, DevOps Engineers, IT Managers, AI Engineers y reclutadores técnicos que necesitan decisiones explicables sobre costo, seguridad y velocidad de entrega.

> **Privacidad y alcance:** el análisis es local, estático y de solo lectura sobre el repositorio objetivo. No ejecuta workflows, no cambia archivos del objetivo y no aplica propuestas. Los datos de ejemplo son sintéticos; los costos son estimaciones o simulaciones, nunca facturas ni ahorros observados.

## Navegación

[Qué resuelve](#qué-problema-resuelve) · [Demostración](#demostración) · [Cómo funciona](#cómo-funciona) · [Instalación](#instalación) · [CLI](#cli) · [Configuración](docs/configuration.md) · [Agentes](#uso-con-agentes) · [Costos](#costos-y-estrategias) · [Seguridad](#seguridad-y-privacidad) · [Metodología](#metodología-spec-driven-development) · [Limitaciones](#limitaciones)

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

Un paquete local, una implementación de reglas y una CLI. La Agent Skill es una interfaz de instrucciones para la CLI; no mantiene una segunda lógica. Los comandos de mantenimiento diagnostican y gestionan únicamente la propia instalación.

- Python 3.11+ y `argparse` para la CLI.
- PyYAML 6.0.4 con loader seguro para analizar YAML.
- JSON como modelo común de resultados.
- HTML, CSS y JavaScript nativos para el dashboard offline.
- Sin backend, base de datos, contenedor obligatorio, CDN o servicio permanente.

Consulta el [diagrama](docs/assets/diagrams/architecture.svg) y la [decisión arquitectónica](docs/architecture/overview.md).

## Instalación

Instala Python 3.11+, pipx y descarga o clona el checkout de PipelineForge. El instalador no descarga scripts remotos ni solicita privilegios administrativos. La instalación local no requiere una cuenta ni servicios permanentes.

~~~sh
./install.sh
pipelineforge --version
pipelineforge doctor
~~~

En Windows PowerShell:

~~~powershell
.\install.ps1
pipelineforge --version
pipelineforge doctor
~~~

Por defecto instala el CLI con pipx y la Skill canónica para Codex y Claude Code a nivel de usuario. Usa --scope project para una Skill local al proyecto, --cli-only o --skill-only para elegir componentes, y --agent codex|claude|both para elegir hosts. La opción --wheel FILE --sha256 DIGEST acepta solo un wheel local con digest obtenido de una fuente confiable. Consulta docs/installation.md.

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
pipelineforge --version
pipelineforge doctor
pipelineforge doctor --json
```

Inicializa y valida la configuración persistente opcional del proyecto:

```sh
pipelineforge init --profile startup
pipelineforge config validate
pipelineforge config show
```

Los perfiles solo ofrecen sugerencias; los valores desconocidos permanecen desconocidos. Consulta la [guía de configuración](docs/configuration.md) y [su versión en inglés](docs/configuration.en.md).

Las propuestas no se aplican. Revisa runtimes, comandos y política del proyecto antes de usarlas.

### Discovery y diseño de arquitectura CI/CD

```sh
pipelineforge discover /ruta/al/proyecto --json-out /tmp/discovery.json
pipelineforge design /ruta/al/proyecto --json-out /tmp/design.json --html-out /tmp/design.html
pipelineforge design /ruta/al/proyecto --strategy economy
pipelineforge design /ruta/al/proyecto --strategy balanced
pipelineforge design /ruta/al/proyecto --strategy high-assurance
```

El diseño distingue comandos declarados de comandos ejecutados (no se ejecutan), datos desconocidos de estimaciones y propuestas conceptuales de workflows listos para producción. Sin `pipelineforge.yaml`, los datos no provistos permanecen desconocidos. Los archivos resultantes se guardan fuera del proyecto inspeccionado.

Consulta la [guía de discovery y diseño](docs/pipeline-design.md), [estrategias de pruebas](docs/testing-strategies.md) y [asesor de infraestructura](docs/infrastructure-advisor.md).

## Uso con agentes

El contenido canónico está en skills/pipelineforge/SKILL.md. Ambos agentes usan la misma CLI instalada:

- **Codex:** ~/.agents/skills/pipelineforge/ para el usuario o .agents/skills/pipelineforge/ para el proyecto.
- **Claude Code:** ~/.claude/skills/pipelineforge/ para el usuario o .claude/skills/pipelineforge/ para el proyecto.

El instalador mantiene un registro de propiedad con digest para actualizar o quitar solo archivos administrados y sin cambios. La existencia de SKILL.md en la ruta no demuestra que el agente lo haya descubierto o activado. Esta entrega documenta las ubicaciones oficiales y no afirma descubrimiento empírico en hosts que no se probaron. Consulta docs/agent-skills.md.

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

## Estado del proyecto

| Entrega | Estado verificable |
|---|---|
| Foundation v0.1.0 | Publicada en [GitHub Releases](https://github.com/SalvadorAndrade/pipelineforge/releases/tag/v0.1.0). |
| S001 | Implementación y publicación aceptadas bajo excepción limitada; la reconciliación administrativa y G3 permanecen pendientes por DEF-001/DEF-002 de SpecForge. |
| S003 · Professional Distribution | Trabajo en rama independiente con autorización de excepción del Product Owner; no se registra como sprint canónico activo. La versión 0.2.0.dev0 es trabajo no publicado. |

S003 no modifica el tag v0.1.0, no ejecuta Actions y no declara cerrados S001 ni G3. Consulta el [changelog](CHANGELOG.md), las [notas Foundation](docs/releases/v0.1.0.md) y el [plan S003](docs/planning/sprint-003-professional-distribution.md).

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
