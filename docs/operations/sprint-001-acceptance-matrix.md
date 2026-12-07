# Matriz de aceptación independiente — Sprint 001

**Estado:** preparada; ninguna review ni decisión aceptada/rechazada está registrada. Los registros JSON bajo `acceptance-candidates/` son plantillas incompletas, no registros canónicos.

| Task | Criterio | Criterio obligatorio | EVD exacta | Test exacto | Review candidata | Limitación relevante |
|---|---|---:|---|---|---|---|
| `TASK-S001-CORE` | `CA-001` r1 | sí | `EVD-S001-CORE` r4 | `TEST-S001-CORE` r2 (static) | `REV-S001-CORE-PO` r1, pendiente | Auditoría estática: no ejecuta el repositorio objetivo. Acceso a métricas GitHub no consultado. |
| `TASK-S001-CORE` | `CA-002` r1 | sí | `EVD-S001-CORE` r4 | `TEST-S001-CORE` r2 (static) | `REV-S001-CORE-PO` r1, pendiente | Evidencia del fixture/proyecto sintético; ningún hallazgo sobre repositorios de terceros en esta entrega. |
| `TASK-S001-CORE` | `CA-003` r1 | sí | `EVD-S001-CORE` r4 | `TEST-S001-CORE` r2 (static) | `REV-S001-CORE-PO` r1, pendiente | Minutos se redondean por job. Plan/cuotas/uso real pueden ser desconocidos; no hubo consulta de billing. |
| `TASK-S001-CORE` | `CA-004` r1 | sí | `EVD-S001-CORE` r4 | `TEST-S001-CORE` r2 (static) | `REV-S001-CORE-PO` r1, pendiente | Costos de self-hosted e impactos de espera dependen de inputs del operador; datos faltantes permanecen unknown. |
| `TASK-S001-CORE` | `CA-007` r1 | sí | `EVD-S001-CORE` r4 | `TEST-S001-CORE` r2 (static) | `REV-S001-CORE-PO` r1, pendiente | Verificación se hizo con fixture local; la propuesta se escribe fuera del objetivo y no aplica cambios. |
| `TASK-S001-OUTPUTS` | `CA-005` r1 | sí | `EVD-S001-OUTPUTS` r4 | `TEST-S001-OUTPUTS` r2 (static) | `REV-S001-OUTPUTS-PO` r1, pendiente | Dashboard self-contained y offline; los datos visibles de demo son sintéticos, no resultados reales. |
| `TASK-S001-OUTPUTS` | `CA-006` r1 | sí | `EVD-S001-OUTPUTS` r4 | `TEST-S001-OUTPUTS` r2 (static) | `REV-S001-OUTPUTS-PO` r1, pendiente | Prueba documentada con texto hostil sintético; no equivale a auditoría de toda plataforma/host externo. |
| `TASK-S001-OUTPUTS` | `CA-007` r1 | sí | `EVD-S001-OUTPUTS` r4 | `TEST-S001-OUTPUTS` r2 (static) | `REV-S001-OUTPUTS-PO` r1, pendiente | Verificación se hizo con fixture local; la propuesta se escribe fuera del objetivo y no aplica cambios. |
| `TASK-S001-VALIDATION` | `CA-001` r1 | sí | `EVD-S001-VALIDATION` r4 | `TEST-S001-E2E` r2 (documentary) | `REV-S001-VALIDATION-PO` r1, pendiente | Auditoría estática: no ejecuta el repositorio objetivo. Acceso a métricas GitHub no consultado. |
| `TASK-S001-VALIDATION` | `CA-002` r1 | sí | `EVD-S001-VALIDATION` r4 | `TEST-S001-E2E` r2 (documentary) | `REV-S001-VALIDATION-PO` r1, pendiente | Evidencia del fixture/proyecto sintético; ningún hallazgo sobre repositorios de terceros en esta entrega. |
| `TASK-S001-VALIDATION` | `CA-003` r1 | sí | `EVD-S001-VALIDATION` r4 | `TEST-S001-E2E` r2 (documentary) | `REV-S001-VALIDATION-PO` r1, pendiente | Minutos se redondean por job. Plan/cuotas/uso real pueden ser desconocidos; no hubo consulta de billing. |
| `TASK-S001-VALIDATION` | `CA-004` r1 | sí | `EVD-S001-VALIDATION` r4 | `TEST-S001-E2E` r2 (documentary) | `REV-S001-VALIDATION-PO` r1, pendiente | Costos de self-hosted e impactos de espera dependen de inputs del operador; datos faltantes permanecen unknown. |
| `TASK-S001-VALIDATION` | `CA-005` r1 | sí | `EVD-S001-VALIDATION` r4 | `TEST-S001-E2E` r2 (documentary) | `REV-S001-VALIDATION-PO` r1, pendiente | Dashboard self-contained y offline; los datos visibles de demo son sintéticos, no resultados reales. |
| `TASK-S001-VALIDATION` | `CA-006` r1 | sí | `EVD-S001-VALIDATION` r4 | `TEST-S001-E2E` r2 (documentary) | `REV-S001-VALIDATION-PO` r1, pendiente | Prueba documentada con texto hostil sintético; no equivale a auditoría de toda plataforma/host externo. |
| `TASK-S001-VALIDATION` | `CA-007` r1 | sí | `EVD-S001-VALIDATION` r4 | `TEST-S001-E2E` r2 (documentary) | `REV-S001-VALIDATION-PO` r1, pendiente | Verificación se hizo con fixture local; la propuesta se escribe fuera del objetivo y no aplica cambios. |

## Artefactos para inspección

- Plan S001 r4 y especificaciones task-scoped r5.
- Catálogo de aceptación r12.
- Las EVD r4 vinculan digest, commit de origen, requisitos, SPEC, tests y criterios.
- Reporte previo: `docs/operations/sprint-001-validation.md` y `.json` (10/10 tests reportados; no repetidos en esta preparación; stdout crudo no retenido).
- Límites comunes EVD: Actions/métricas autenticadas no ejecutadas/consultadas; autodetección host-specific de Skill no verificada empíricamente; los datos del dashboard son sintéticos.

## Reviews candidatas

- `docs/operations/acceptance-candidates/REV-S001-CORE-PO-candidate.json`: plantilla deliberadamente no canónica, sin identidad del revisor, decisión, rationale, fecha ni source commit.
- `docs/operations/acceptance-candidates/REV-S001-OUTPUTS-PO-candidate.json`: plantilla deliberadamente no canónica, sin identidad del revisor, decisión, rationale, fecha ni source commit.
- `docs/operations/acceptance-candidates/REV-S001-VALIDATION-PO-candidate.json`: plantilla deliberadamente no canónica, sin identidad del revisor, decisión, rationale, fecha ni source commit.

Cada criterio necesita una decisión humana real `accepted` o `rejected` y un rationale. Una decisión rechazada debe documentar el trabajo pendiente. No enviar los candidatos con `specforge record save` hasta completarlos y validarlos.
