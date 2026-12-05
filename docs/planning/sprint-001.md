# Sprint 001 — Functional MVP

**Estado:** autorizado; empieza después de la baseline S000 en rama `feature/sprint-001-functional-mvp`. S002 no se inicia.

## Entrega

Un monolito modular Python 3.11+ que inspecciona repositorios locales sin ejecutar ni modificar el objetivo; descubre stack/tests/workflows; audita GitHub Actions; estima costos condicionados; compara cloud, self-hosted e híbrido; produce recomendaciones YAML/diffs, JSON, dashboard offline interactivo y Agent Skill para Codex/Claude Code sobre el mismo núcleo.

## Orden y cierre

1. `TASK-S001-CORE` (45%): discovery, parser seguro, inventario, reglas prioritarias, costos, evaluación de infra y estrategia.
2. `TASK-S001-OUTPUTS` (35%): CLI mínima, reporte JSON, dashboard/simulador offline, propuestas y skill.
3. `TASK-S001-VALIDATION` (20%): pruebas focalizadas, ejemplo end-to-end sintético, revisión read-only/secretos/sanitización, documentación de límites.

Las tareas y referencias exactas están en `.specforge/sprint-001.json`. El código comparte un único paquete; sin base de datos, backend, Docker, framework frontend, instalación de servicios o plugin registry. PyYAML es la única dependencia de ejecución y se fijará en el paquete.

## Criterios de cierre

- Cada prioridad del brief tiene regla o salida explícita `unknown/not_applicable` con evidencia; los riesgos inferidos no se presentan como hechos.
- Cálculo reproducible; por job redondea minutos conforme a fuente vigente. Precios/métricas desconocidos quedan desconocidos; runners propios incluyen costos operativos cuando se informen.
- Dashboard funciona offline y actualiza el simulador localmente; reportes derivan del mismo modelo y no interpolan HTML no escapado.
- `IMPLEMENT` solo crea propuestas/diffs en una salida elegida; no muta el repositorio analizado.
- Tests locales cubren parser/reglas/costo/JSON/HTML/read-only sobre fixtures sintéticos; ninguna GitHub Action se ejecuta.
- Push se limita a esta rama; Draft PR a `main` si sigue siendo una base válida. No merge.
