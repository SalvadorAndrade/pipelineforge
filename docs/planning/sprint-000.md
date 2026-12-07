# Sprint 000 — Discovery & Architecture

**Estado:** aceptación condicionada por el Product Owner, evidencia local verificada; baseline inicial en `main` únicamente si todos los gates aplicables están `READY`. Sin iniciar S001 dentro de este sprint.

## Producto y decisión

PipelineForge, de Maginova Lab, es una herramienta local y Agent Skill para ayudar a equipos pequeños y técnicos a evaluar CI/CD por costo, seguridad, calidad y tiempo de entrega. Objetivo v0.1.0: CLI + un núcleo Python 3.11+ que analiza GitHub Actions sin ejecutar código objetivo, compara escenarios con datos declarados, produce JSON/dashboard offline y propone cambios revisables.

Las decisiones vigentes, límites de confianza y roadmap de tres sprints están en [arquitectura](../architecture/overview.md). La visibilidad **pública** de `SalvadorAndrade/pipelineforge` fue confirmada expresamente; no se cambia la configuración del repo. La autorización y procedencia están en [registro de reconciliación](../operations/authorization-architecture-reconciliation.md).

## Evidencia de contexto

- Verificado: `main`, HEAD local `17f862311f64e2284452ac36c8c5d9af69fc895d`, árbol limpio al recuperar contexto.
- Verificado: `origin` es `https://github.com/SalvadorAndrade/pipelineforge.git`; el remoto no anunció `HEAD` ni branches tras fetch; se omitió pull porque no hay base compatible.
- Verificado: repo público, sin rama base inicial; no cambiar visibilidad.
- Verificado: SpecForge Core v0.1.0, tag `v0.1.0`, commit `3129e4f6f0ff7c98617d803f8213039d31a9cb95`; el checkout temporal no se modificó.
- Verificado: no hay workflows en `.github/workflows`; por esta razón un push de commits no ejecuta GitHub Actions desde este repositorio. Se revalidará antes de cada push.
- Verificado: Python local 3.12; producto objetivo Python 3.11+. No hay métricas históricas de Actions ni plan de facturación del usuario.
- Inferencia: riesgo moderado; recomendaciones incorrectas podrían aumentar costos o debilitar pipelines.

## Readiness Gates

| Gate | Resultado | Evidencia |
|---|---|---|
| G0 Discovery | `READY` | Identidad, objetivo, usuarios, presupuesto, visibilidad pública intencional, límites y preguntas no bloqueantes en `.specforge/discovery.json`; contradicción CON-001 resuelta por autorización expresa. |
| G1 Arquitectura | `READY` | Manifest, arquitectura simplificada, dependencias mínimas y roadmap de tres sprints. |
| G2 Implementación | Aplicable a S001; no es gate de cierre S000 | La autorización S001 existe y tiene alcance limitado en el registro de reconciliación; no habilita Actions, despliegue, infraestructura ni gasto. |
| G3 Cierre | Requiere evaluación final de `pre_close` | Plan S000-r3, especificaciones r4 y pruebas TEST-S000 ya fueron reconciliados con registros append-only; falta evidencia de ejecución, revisión independiente y transiciones válidas. Véase [reconciliación G3](../operations/sprint-000-g3-reconciliation.md). |

No se requieren todos los gates en toda fase: G0/G1 preceden la definición del proyecto; G2 gobierna preparación/implementación y operaciones externas; G3 evalúa `pre_close` y `final_close`. G3 no es prerrequisito para abrir un Draft PR cuyo propósito sea obtener revisión independiente, pero sí para el cierre formal del sprint. Un gate no amplía permisos ni reemplaza evidencia.

## Criterios de aceptación de S000

| ID | Criterio | Evidencia |
|---|---|---|
| CA-S000-01 | Estado de repositorio, discovery, riesgos y restricciones están registrados con hechos separados de inferencias. | Este documento y `.specforge/discovery.json`; Git y GitHub verificados. |
| CA-S000-02 | SpecForge fijado por versión/commit, ejecutado sin cambios al framework. | Identidad en manifest; validación local v0.1.0. |
| CA-S000-03 | Arquitectura, decisiones, aceptación, roadmap y frontera de S001/S002 son explícitos y orientados a MVP rápido. | `docs/architecture/overview.md`, este documento y registro de decisiones. |
| CA-S000-04 | Plan trazable y validado por el SpecForge fijado; checkpoint/handoff íntegros. | `.specforge/records/` y verificaciones CACCP de cierre. |

### Riesgos/bloqueos

- `CON-001` se resolvió: pública intencional y autorizada. No abrir de nuevo salvo nueva instrucción del dueño.
- Inputs de uso, tarifa de cuenta, duración/volumen, retención y costo operativo self-hosted no se conocen; el motor debe declararlos desconocidos o pedirlos.
- No ejecutar workflows ni acceder ahora a métricas privadas.
- Bloqueo real de cierre S000: faltan registros de evidencia de ejecución y revisión independiente por criterio, además de transiciones de ciclo de vida sustentadas. No se simulan para obtener `READY`.

## Roadmap y límites

- **S000 Discovery & Architecture:** este registro y decisiones, terminado antes de implementar.
- **S001 Functional MVP:** autorizado separadamente en el registro de reconciliación. Implementar núcleo local/CLI, Actions estático, reglas prioritarias, estimación determinista, estrategia/propuesta YAML, JSON, dashboard offline y Skill Codex/Claude Code; validación local focalizada.
- **S002 Validation, Portfolio & Release:** fuera de alcance y no autorizado.

S001 no puede escribir en repositorios analizados. `IMPLEMENT` genera archivos de propuesta/diff/plan en la salida solicitada; no aplica cambios. No Actions, merge, deploy, infraestructura ni costos adicionales.

## Pricing y procedencia

Las tarifas de Actions varían según tipo de runner y condiciones de cuenta. La página oficial revisada el 2026-12-04 registra redondeo al minuto por job, tarifa pública Linux x64 estándar de USD 0.006/min, Windows x64 estándar USD 0.010/min y macOS estándar USD 0.062/min; uso de runner estándar en repositorio público es gratuito para Actions, y self-hosted no genera cargo de minutos de GitHub. Esto no significa que la operación propia cueste cero. Consultar [tarifas de runners](https://docs.github.com/en/billing/reference/actions-runner-pricing) y [billing/usage](https://docs.github.com/en/actions/concepts/billing-and-usage) antes de cada snapshot; incluidos, almacenamiento y cargos pueden depender de plan/cuenta.

## Disposición

El Product Owner autoriza aceptar S000 solo si los gates aplicables, evidencia, integridad del contexto y revisión de publicación son satisfactorios. Aceptación registrada en el artefacto de cierre y transición canónica de SpecForge cuando el evaluador lo permita. El push inicial de `main` está autorizado si se cumplen esas condiciones; sin PR para el repositorio vacío.
