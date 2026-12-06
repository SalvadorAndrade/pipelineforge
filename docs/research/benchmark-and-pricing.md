# Benchmark acotado y política de costos

**Consultado:** 2026-12-05. La información de precios y disponibilidad cambia; refrescar antes de cualquier cálculo de release.

## Benchmark de producto y arquitectura

| Necesidad | Decisión para PipelineForge | Motivo |
|---|---|---|
| Skill para Codex y Claude Code | Agent Skills estándar `SKILL.md` con procedimientos/referencias; misma fuente, adaptador de instalación ligero por host | La estructura de skills ya permite instrucciones, scripts y referencias progresivas en ambas superficies. |
| Métricas actuales de CI | Adaptador opcional GitHub CLI/API, read-only y no requerido | La API trae valor para tiempos reales, pero no se debe inferir de YAML; análisis estático queda útil sin credenciales. |
| Dashboard | HTML/CSS/JS embebidos, sin CDN | Cumple offline y evita servicio/mantenimiento y fuga de datos del repositorio. |
| Costo/optimización | Reglas locales explicables y snapshot de tarifa | Las tarifas cambian y los planes aplican saldo incluido, redondeo por job, almacenamiento y límites distintos. |
| Proveedores | GitHub Actions únicamente en v0.1.0 | Mantener un parser, modelo de hallazgos y evaluación probados; proveedores futuros requieren designadores distintos. |
| Parseo Actions YAML | PyYAML seguro, como única dependencia de runtime | Evita implementar un parser YAML propio; upstream indica licencia MIT. La versión exacta se fijará en S001. |

**Fuentes oficiales revisadas:**

- GitHub: estándar GitHub-hosted en repos públicos y runners self-hosted tienen uso de Actions sin cobro por minuto; repos privados consumen uso incluido y se cobra excedente. El saldo incluido depende del plan, no se supone disponible para esta cuenta: [Billing and usage](https://docs.github.com/en/actions/concepts/billing-and-usage).
- GitHub: rates por SKU y nota de redondeo al minuto completo por job; los larger runners tienen tablas distintas y cargos propios incluso en repos públicos. [Actions runner pricing](https://docs.github.com/en/billing/reference/actions-runner-pricing).
- Tarifas listadas para runners estándar al consultar el 2026-12-05: Linux slim x64 USD 0.002/min, Linux x64 2-core USD 0.006/min, Linux arm64 2-core USD 0.005/min, Windows x64 2-core USD 0.010/min, Windows arm64 2-core USD 0.008/min y macOS estándar USD 0.062/min. No representan el cargo de una cuenta concreta: cuotas, uso de repositorio público, multiplicadores y saldo del plan cambian el monto facturado. [Tabla oficial](https://docs.github.com/en/billing/reference/actions-runner-pricing).
- PyYAML upstream publica su licencia MIT y recomienda `safe_load` para entradas no confiables. PipelineForge restringirá la carga a tipos YAML simples y límites locales. [Repositorio y licencia](https://github.com/yaml/pyyaml/).
- En la consulta del 2026-12-04, PyPI mostraba PyYAML 6.0.4 (release 2026-11-20), licencia MIT y `Requires-Python >=3.10`; v0.1.0 fija esa versión para Python 3.11+. [Metadatos de PyYAML 6.0.4](https://pypi.org/project/PyYAML/6.0.4/).
- GitHub: límites y cupos de almacenamiento dependen del plan y la superficie; reportes de métricas no reflejan multiplicadores de minutos. [Actions limits](https://docs.github.com/en/actions/reference/limits).
- Claude Code: custom Skills de directorio con `SKILL.md`, vía personal o `.claude/skills/`; cada superficie se instala por separado. [Agent Skills](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview).
- OpenAI: las Skills usan `SKILL.md`, nombre/descripción e instrucciones con referencias/scripts opcionales; Codex puede usar Skills como capa de procedimiento. [Skills](https://developers.openai.com/plugins/concepts/skills).

S000 solo registró el requisito de procedencia; S001 incorporó el snapshot versionado en `src/pipelineforge/data/pricing/github-actions-2026-12.json`. El motor no modela larger runners, custom images, cuotas de cuenta ni storage rate sin inputs. Los rates de runner estándar no son factura de cuenta.

## Límites de estimación

- Métricas de uso no equivalen directamente a costo: considerar tipo de runner y multiplicador, minutos incluidos por plan, concurrentes, redondeo por job y facturación de almacenamiento.
- Los self-hosted no tienen cargo de minuto de Actions según política actual consultada; hardware, electricidad, mantenimiento, aislamiento, disponibilidad, incidentes y tiempo de ingeniería sí pueden generar costos incrementales.
- Sin plan GitHub y límites reales de cuenta, costo base y saldo disponible son desconocidos.
- Sin historial autorizado, duración, frecuencia y cancelaciones son inputs de escenario, no observaciones reales.
- El dashboard debe guardar valores, fuentes y timestamp del snapshot utilizado y señalar cuando la política consultada quedó obsoleta.
