# Reconciliación de trazabilidad y obligatoriedad — S001

## Corrección del modelado

El código oficial de SpecForge Core v0.1.0 en `src/specforge/spec_engine.py` compara cada `specification_ref` de un task contra el conjunto completo de `requirement_refs` y `acceptance_refs` de ese task (bucle de trazabilidad alrededor de las líneas 300–318). Por ello, el modelo anterior, que repartía el task CORE entre SPEC-PF-001/002/004, no cumplía el contrato explícito del evaluador: cada SPEC enlazada debía cubrir el task completo.

La corrección conserva alcance, requisitos y criterios. Se añadieron especificaciones de task compuestas, basadas en la unión literal de las especificaciones aprobadas existentes:

- `SPEC-PF-009`: CORE — REQ-PF-001/002/004 y CA-001/002/003/004/007.
- `SPEC-PF-010`: OUTPUTS — REQ-PF-003/004 y CA-005/006/007.
- `SPEC-PF-011`: VALIDATION — REQ-PF-001/002/003/004 y CA-001..CA-007.

Cada task S001 enlaza ahora una sola especificación compuesta. No se añadieron comportamientos, requisitos ni criterios; no se cambió SpecForge Core ni se alteraron evaluadores. Las especificaciones originales permanecen en el historial canónico.

## Obligatoriedad

El catálogo r11 marcaba CA-001..CA-007 con `mandatory: false`, aunque los tres tasks que los enumeran tenían `required_for_closure: true`. La autorización consolidada pidió reconciliar explícitamente la contradicción. El catálogo r12 marca esos siete criterios `mandatory: true`: cada criterio está asignado al menos a un task obligatorio y es una condición de aceptación/cierre. La Validation task cubre el conjunto completo. La actualización no declara criterios aceptados ni reemplaza las reviews pendientes del Product Owner.

Para preservar la integridad de las referencias de S000, las entradas CA-S000-01..04 mantienen sus revisiones y se actualizó el SHA-256 de `.specforge/sprint-001.json` a los bytes del plan S001 r4; el contenido del plan conserva las mismas tareas, criterios, dependencias y pesos.

## Artefactos canónicos

- Especificaciones: `.specforge/records/specifications/specifications-r5.json`.
- Catálogo de aceptación: `.specforge/records/acceptance/acceptance-r12.json` y `.specforge/acceptance-catalog.json`.
- Plan: `.specforge/records/sprints/S001-r4.json` y `.specforge/sprint-001.json`.
- La traza y G3 se reevaluarán sobre EVD vigentes y el bundle actualizado. Las decisiones `accepted`/`rejected` por CA-001..CA-007 siguen requiriendo reviews canónicas auténticas; esta reconciliación no las inventa.
