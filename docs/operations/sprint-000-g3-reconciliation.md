# Reconciliación de G3 — Sprint 000

## Aplicabilidad según SpecForge Core v0.1.0

G3 es readiness para **cerrar** un sprint y tiene dos etapas:

- `pre_close` evalúa el alcance aprobado, trazabilidad REQ→SPEC→AC→TASK→TEST→EVD→REVIEW, evidencia vigente por criterio, revisiones independientes, dependencias, límites de recursos, transiciones y continuidad CACCP. Antes de cerrar, el sprint debe estar en `active`, `review` o `accepted`.
- `final_close` vuelve a exigir la aceptación de tareas y el sprint en `accepted`, y valida un handoff vigente ligado al checkpoint actual. Solo añade evidencia post-integración cuando la política de integración lo requiere. S000 usa `integration_policy: none`, así que no necesita integración de PR.
- G3 no ejecuta el cierre ni autoriza merge. Para cerrar hace falta una transición canónica posterior a `closed`, un reporte `final_close` `READY` y la declaración de aprobación `sprint.close`.

G0/G1 preparan Discovery/Manifest; G2 se aplica a una actividad concreta como implementación o publicación; G3 es el control de cierre. G3 no es requisito para abrir un Draft PR destinado a revisión. Un Draft PR tampoco sustituye evidencia, reviews ni transiciones.

Fundamento en SpecForge Core v0.1.0, tag `v0.1.0`, commit `3129e4f6f0ff7c98617d803f8213039d31a9cb95`: `src/specforge/readiness.py`, `src/specforge/spec_engine.py`, `src/specforge/sprint_engine.py`, `src/specforge/schemas/evaluation-bundle.schema.json`, `evidence-record.schema.json`, `review-record.schema.json`, `transition-event.schema.json`, `docs/architecture/spec-engine.md`, `docs/architecture/state-and-permissions.md` y pruebas `test_g3_is_implemented_and_g4_g5_remain_blocked`, `test_fixture_a_successful_sprint_g3_is_ready_without_close_authority` y `test_synthetic_local_sprint_lifecycle_can_close_after_g3_without_external_integration`.

## Evidencia S000 preservada

El RecordStore canónico contiene evidencia con resultados de ejecución y hashes verificables:

- `EVD-S000-DISCOVERY-r1`: `TASK-S000-DISCOVERY` (rol asignado `implementer`), criterios `CA-S000-01` y `CA-S000-02` r6, test `TEST-S000-01` r1. Enlaza Discovery, planning y resultados actuales de SpecForge.
- `EVD-S000-ARCHITECTURE-r2`: `TASK-S000-ARCHITECTURE` (rol asignado `architect`), criterios `CA-S000-03` y `CA-S000-04` r6, test `TEST-S000-02` r1. Enlaza arquitectura, plan y validaciones CACCP/SpecForge. La r1 se conserva como historial; su rol `implementer` no coincidía con el plan y el evaluador la rechazó. La r2 corregida valida.

El [bundle canónico](sprint-000-g3-preclose-bundle.json) usa las revisiones actuales y EVD r1/r2. La validación actual de SpecForge está en [sprint-000-current-validation.json](sprint-000-current-validation.json). Las comprobaciones de Discovery, Manifest, G0, G1, plan y especificaciones pasan; `restore` y `context-audit` pasan con checkpoint/handoff actuales.

## Resultado G3

Evaluación posterior a la reconciliación y con contexto CACCP válido:

| Control | `pre_close` | `final_close` | Resultado |
|---|---|---|---|
| Alcance aprobado / scope efectivo / recursos | PASS | PASS | Plan S000-r3 y `SCOPE-r1` válidos; sin registros de consumo que revisar. |
| Trazabilidad | READY | READY | Ambas EVD están vigentes y cubren los cuatro criterios obligatorios. |
| Aceptación independiente | FAIL | FAIL | Faltan dos reviews independientes con decisiones por criterio sobre EVD exactas. |
| Estado del sprint | FAIL | FAIL | Sprint y tareas siguen `proposed`; `pre_close` requiere actividad/review/accepted y `final_close` exige accepted. |
| Continuidad de contexto | PASS | PASS | Checkpoint y referencias CACCP actuales válidos. |
| Handoff | No aplica | PASS | El handoff activo está ligado al checkpoint actual y no concede permisos. |
| Integración posterior | No aplica | No aplica | La política de integración es `none`. |

Por tanto ambos resultados G3 son `BLOCKED`; esto no es un fallo funcional del MVP. La aceptación administrativa condicionada de S000 no es una review independiente ni la transición canónica `accepted/closed`.

## Intervención humana exacta

El plan asigna literalmente `Product Owner` como reviewer actor de ambos tasks; esa identidad debe ser distinta de `Codex`, que registró las EVD. En cada REV, `reviewer.identity` debe coincidir con `Product Owner` y `reviewer.role` debe ser `reviewer` o `architect` (el validador no acepta `product_owner` como rol de revisión independiente). `implementer` debe conservar la identidad y rol asignados en la tarea (`Codex`/`implementer` para Discovery; `Codex`/`architect` para Architecture). El Product Owner debe revisar estos artefactos antes de emitir una decisión:

1. `EVD-S000-DISCOVERY-r1.json`, `.specforge/discovery.json`, `docs/planning/sprint-000.md` y `docs/operations/sprint-000-current-validation.json`.
2. `EVD-S000-ARCHITECTURE-r2.json`, `docs/architecture/overview.md`, `.specforge/sprint-000.json` y `docs/operations/sprint-000-current-validation.json`.
3. `docs/operations/sprint-000-g3-preclose-bundle.json` y `docs/operations/sprint-000-acceptance.md` para comprobar que la aceptación administrativa no se presenta como cierre.

Debe decidir `accepted` o `rejected` para cada criterio: `CA-S000-01` r6, `CA-S000-02` r6, `CA-S000-03` r6 y `CA-S000-04` r6, con una justificación concreta por decisión. Si la identidad humana que efectivamente firma no corresponde al actor lógico `Product Owner` registrado en el plan, primero debe reconciliarse la asignación con un mecanismo canónico; no se debe sustituir ni inventar una identidad. Las reviews se guardan como records `REV-*` que referencian el task, las decisiones individuales y el EVD exacto; se validan y persisten con `specforge record save --kind reviews --input <review.json> --apply --json`. Una decisión de rechazo mantiene bloqueado el criterio y requiere corregir/agregar evidencia, no alterar la review.

Después, solo con decisiones reales, se registran mediante `specforge sprint transition --input <transition-payload.json> --apply --json` los pasos permitidos de sprint y tasks: sprint `proposed → planned → approved → active → review → accepted`, y cada task `proposed → ready → in_progress → review → accepted`; EVD/review usan su lifecycle canónico de `submitted → accepted`. Cada evento requiere secuencia, actor, `recorded_by`, timestamp, commit, plan `S000-r3`, scope `SCOPE-r1`, evidencia/review exactas y la aprobación aplicable. El plan ya referencia una declaración `sprint.approve`, pero no autentica identidad/permisos. Antes de `closed`, el Product Owner debe proporcionar una declaración válida nueva `sprint.close` para `sprint:S000`; luego se vuelve a evaluar G3 con un handoff que corresponda al checkpoint vigente. No se crean reviews, identidades ni transiciones por anticipado.
