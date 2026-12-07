# Solicitud de aceptación del MVP — Sprint 001

**Estado:** `trace audit` READY; aceptación funcional, transiciones de aceptación y cierre S001 pendientes.

## Modelo y obligatoriedad reconciliados

El plan canónico r4 enlaza una especificación compuesta por task, cada una con la unión exacta de requirements y criterios declarados por ese task. El catálogo r12 marca CA-001..CA-007 como `mandatory: true`, coherente con `required_for_closure: true`. La justificación está en `docs/operations/sprint-001-traceability-reconciliation.md`. Esto no afirma que ningún criterio esté satisfecho.

## Decisiones PO requeridas

El Product Owner debe inspeccionar los artefactos y registrar tres reviews auténticas mediante SpecForge Core v0.1.0. En cada criterio elige `accepted` o `rejected`, añade rationale específico y usa la identidad/rol reales del revisor:

1. `REV-S001-CORE-PO-r1`: `TASK-S001-CORE`, `EVD-S001-CORE-r4`, criteria CA-001/002/003/004/007.
2. `REV-S001-OUTPUTS-PO-r1`: `TASK-S001-OUTPUTS`, `EVD-S001-OUTPUTS-r4`, criteria CA-005/006/007.
3. `REV-S001-VALIDATION-PO-r1`: `TASK-S001-VALIDATION`, `EVD-S001-VALIDATION-r4`, criteria CA-001..007.

Los tests exactos son `TEST-S001-CORE-r2`, `TEST-S001-OUTPUTS-r2` y `TEST-S001-E2E-r2`. La plantilla está en `docs/operations/sprint-001-po-acceptance-decision-template.md`. Revisar además plan S001 r4, código, README ES/EN, dashboard offline, capturas sintéticas y reporte de validación. No se repitió la suite de producto; el reporte existente registra 10/10 tests, sin stdout crudo archivado.

Si una decisión es `rejected`, dejar el criterio pendiente con el trabajo concreto necesario; no aceptar task ni sprint.

## Bloqueo de transición oficial

`trace audit` ahora devuelve READY y cada EVD r4 valida. Sin embargo, la aplicación de `proposed -> planned` fue rechazada como `STALE` tras un preview válido. SpecForge Core compara toda la carpeta histórica de transiciones (incluido S000) con el bundle S001 scoped; el bundle mixto también fallaría replay por entidades fuera del plan. El intento no escribió ningún evento. La causa y límite están documentados en `docs/operations/sprint-001-transition-lifecycle-blocker.md`.

Por tanto, se requieren dos resoluciones antes de merge: las tres reviews PO y una vía oficial compatible para persistir las transiciones S001 sin alterar el Core o falsear el historial. Hasta entonces G3 `pre_close` no queda READY, S001 no se cierra y S002 no se inicia.
