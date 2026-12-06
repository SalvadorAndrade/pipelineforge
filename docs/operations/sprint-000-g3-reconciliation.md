# Reconciliación de G3 — Sprint 000

## Aplicabilidad según SpecForge Core v0.1.0

G3 es la readiness de **cierre**, con dos fases distintas:

- `pre_close` aplica antes de aceptar/cerrar un sprint. Requiere un bundle con plan de alcance válido, cadena REQ→SPEC→AC→TASK→TEST→EVD→REVIEW, evidencia actual y revisiones independientes para cada criterio obligatorio, transiciones válidas, dependencias y continuidad de contexto.
- `final_close` vuelve a comprobar el cierre y exige handoff íntegro ligado al checkpoint vigente. Añade evidencia post-integración solo para políticas de integración que la requieran. Con `integration_policy: none`, no se necesita PR para cerrar.
- Ninguna fase de G3 autoriza por sí misma un cierre o merge: SpecForge requiere una transición separada y autorización del Product Owner.

Esto se desprende del evaluador `src/specforge/readiness.py`, del contrato `src/specforge/schemas/evaluation-bundle.schema.json`, de `docs/architecture/spec-engine.md` y las pruebas `test_g3_is_implemented_and_g4_g5_remain_blocked`, `test_fixture_a_successful_sprint_g3_is_ready_without_close_authority` y `test_synthetic_local_sprint_lifecycle_can_close_after_g3_without_external_integration` en `tests/test_sprint005_engines.py` del tag v0.1.0 (commit `3129e4f6f0ff7c98617d803f8213039d31a9cb95`). La llamada sin bundle solo prueba la validación de entrada y devuelve `BLOCKED`; no es evidencia de un fallo del sprint.

G0/G1 son prerrequisitos de Discovery/arquitectura. G2 evalúa actividad de implementación u operación específica. G3 es de cierre y no se exige para presentar un Draft PR orientado a revisión; la aceptación final y el merge sí requieren sus controles propios. El Draft PR tampoco convierte una evaluación G3 pendiente en `READY`.

## Evaluación de S000

Bundle reproducible: [sprint-000-g3-preclose-bundle.json](sprint-000-g3-preclose-bundle.json). La primera evaluación real expuso referencias incompatibles en S000-r1. Se reconciliaron mediante registros inmutables del framework: especificaciones r4 con requisitos S000 explícitos, plan S000-r3 con referencias exactas y pruebas `TEST-S000-01/02` validadas por `record save`. Los registros históricos r1–r3 se conservan. El bundle vigente usa solo las revisiones canónicas actuales. No se agregaron resultados de prueba, transiciones, evidencia ni revisiones ficticias.

Evaluación `pre_close` con `specforge v0.1.0`:

| Check | Resultado | Hallazgo |
|---|---|---|
| G3-APPROVED-SCOPE | PASS | El plan y el alcance son estructuralmente válidos. La declaración no autentica actor ni permiso efectivo. |
| G3-TRACEABILITY | NEEDS_REVIEW | Plan S000-r3, especificaciones r4 y pruebas TEST-S000 forman una cadena estructural válida. El bundle no contiene evidencia ni revisiones por criterio; por eso el motor reporta `NEEDS_REVIEW`, no `READY`. |
| G3-INDEPENDENT-ACCEPTANCE | FAIL | No hay evidencia de ejecución ligada exactamente a cada tarea/criterio ni revisión independiente. |
| G3-SPRINT-STATE | FAIL | Sprint y tareas siguen en `proposed`; aún no se han registrado transiciones de ejecución/review/aceptación respaldadas por eventos reales. |
| G3-EFFECTIVE-SCOPE | PASS | `SCOPE-r1` valida. |
| G3-RESOURCE-LIMITS | PASS | No hay ejecuciones de recursos declaradas. |
| G3-CLOSURE-SCOPE | PASS | No hay tareas requeridas canceladas. |
| G3-CONTEXT-CONTINUITY | FAIL en esta evaluación | El checkpoint/handoff anterior apunta a `main` y los archivos modificados aún estaban sin commit. Se actualizará CACCP en la rama de entrega y se repetirá `pre_close`; el estado final de contexto no se infiere de esta corrida. |

### Reconciliación y límites

La aceptación de `sprint-000-acceptance.md` es administrativa y condicional. No registra review independiente ni transición `accepted`/`closed`; por tanto no demuestra G3 ni cierre formal. El Draft PR de S001 es una vía de revisión autorizada, no una aceptación automática. La revisión independiente y cualquier transición de aceptación se registrarán solo después de contar con evidencia y una decisión humana real. No se modifican los evaluadores ni se relajan controles de SpecForge.

La rama propuesta conserva el bundle y este análisis para recuperación CACCP. La evaluación `pre_close` actual devolvió `BLOCKED`, con trace `NEEDS_REVIEW`; se repetirá después del checkpoint/handoff vigente. El Draft PR no requiere aceptación final, pero S000 no se declara cerrado y el merge de S001 no está autorizado.
