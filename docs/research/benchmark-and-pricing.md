# Benchmark acotado y política de costos

**Consultado:** 2026-12-04. La información de precios y disponibilidad cambia; refrescar antes de cualquier cálculo de release.

## Benchmark de producto y arquitectura

| Necesidad | Decisión para PipelineForge | Motivo |
|---|---|---|
| Skill para Codex y Claude Code | Agent Skills estándar `SKILL.md` con procedimientos/referencias; misma fuente, adaptador de instalación ligero por host | La estructura de skills ya permite instrucciones, scripts y referencias progresivas en ambas superficies. |
| Métricas actuales de CI | Adaptador opcional GitHub CLI/API, read-only y no requerido | La API trae valor para tiempos reales, pero no se debe inferir de YAML; análisis estático queda útil sin credenciales. |
| Dashboard | HTML/CSS/JS embebidos, sin CDN | Cumple offline y evita servicio/mantenimiento y fuga de datos del repositorio. |
| Costo/optimización | Reglas locales explicables y snapshot de tarifa | Las tarifas cambian y los planes aplican saldo incluido, redondeo por job, almacenamiento y límites distintos. |
| Proveedores | GitHub Actions únicamente en v0.1.0 | Mantener un parser, modelo de hallazgos y evaluación probados; proveedores futuros requieren designadores distintos. |

**Fuentes oficiales revisadas:**

- GitHub: estándar GitHub-hosted en repos públicos y runners self-hosted tienen uso de Actions sin cobro por minuto; repos privados consumen uso incluido y se cobra excedente. El saldo incluido depende del plan, no se supone disponible para esta cuenta: [Billing and usage](https://docs.github.com/en/actions/concepts/billing-and-usage).
- GitHub: rates por SKU y nota de redondeo al minuto completo por job; los larger runners tienen tablas distintas y cargos propios incluso en repos públicos. [Actions runner pricing](https://docs.github.com/en/billing/reference/actions-runner-pricing).
- GitHub: límites y cupos de almacenamiento dependen del plan y la superficie; reportes de métricas no reflejan multiplicadores de minutos. [Actions limits](https://docs.github.com/en/actions/reference/limits).
- Claude Code: custom Skills de directorio con `SKILL.md`, vía personal o `.claude/skills/`; cada superficie se instala por separado. [Agent Skills](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview).
- OpenAI: las Skills usan `SKILL.md`, nombre/descripción e instrucciones con referencias/scripts opcionales; Codex puede usar Skills como capa de procedimiento. [Skills](https://developers.openai.com/plugins/concepts/skills).

No se incorporan tarifas a un cálculo de PipelineForge en Sprint 000. La tarifa examinada es solo evidencia de que el motor debe tener fuente y fecha; un primer snapshot se decidirá y verificará en Sprint 001.

## Límites de estimación

- Métricas de uso no equivalen directamente a costo: considerar tipo de runner y multiplicador, minutos incluidos por plan, concurrentes, redondeo por job y facturación de almacenamiento.
- Los self-hosted no tienen cargo de minuto de Actions según política actual consultada; hardware, electricidad, mantenimiento, aislamiento, disponibilidad, incidentes y tiempo de ingeniería sí pueden generar costos incrementales.
- Sin plan GitHub y límites reales de cuenta, costo base y saldo disponible son desconocidos.
- Sin historial autorizado, duración, frecuencia y cancelaciones son inputs de escenario, no observaciones reales.
- El dashboard debe guardar valores, fuentes y timestamp del snapshot utilizado y señalar cuando la política consultada quedó obsoleta.
