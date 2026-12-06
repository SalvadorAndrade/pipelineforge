# Aceptación condicionada — Sprint 000

**Fecha de decisión:** 2026-12-04 (America/Mexico_City) · **Estado:** aceptación administrativa condicionada para la baseline inicial; no es cierre canónico de SpecForge. Declaración basada en la autorización condicional del Product Owner; no equivale a revisión independiente de arquitectura ni a autenticación fuera de esta sesión.

## Criterios y evidencia

| Criterio | Resultado | Evidencia |
|---|---|---|
| CA-S000-01 | Cumple | `.specforge/discovery.json`, `docs/planning/sprint-000.md`, `git status`, `git remote -v`, consulta del repo GitHub. |
| CA-S000-02 | Cumple | `.specforge/manifest.json` identifica SpecForge Core v0.1.0 y commit `3129e4f6f0ff7c98617d803f8213039d31a9cb95`; validación local del CLI fijado. |
| CA-S000-03 | Cumple | `docs/architecture/overview.md`, `docs/planning/sprint-000.md` y `docs/operations/authorization-architecture-reconciliation.md`. |
| CA-S000-04 | Cumple | Ejecuciones y estados con exit codes en `docs/operations/sprint-000-readiness.json`: plan `VALID`, G0/G1 `READY`, manifest `VALID`. |

## Readiness y publicación

- G0 Discovery: `READY`; contradicciones: ninguna. CON-001 se resolvió mediante decisión explícita de que el repo público es intencional.
- G1 Arquitectura: `READY`; manifest válido y stack/roadmap coherentes con el MVP simplificado.
- G2: no aplica al cierre de S000; implementación S001 queda autorizada después de la baseline.
- G3: aplica al cierre de S000. La evaluación con bundle y la reconciliación append-only están registradas en [reconciliación G3](sprint-000-g3-reconciliation.md); faltan evidencia/revisión independiente y transiciones de aceptación. La evaluación anterior sin bundle no se considera incumplimiento.
- Riesgos de publicación revisados localmente: no se incluirán archivos privados, credenciales, rutas personales ni datos reales de repositorios objetivo; sin workflows Actions presentes.
- La baseline se publica en `main` porque el remoto verificado carece de rama/HEAD base. No se crea PR para S000.

## Disposición

El Product Owner autorizó aceptar y cerrar S000 si las condiciones pasaban. Se registra la decisión como **aceptación administrativa condicionada para publicar la baseline**, no como S000 `accepted`/`closed` en SpecForge. La evaluación G3 actual no satisface el cierre. El Draft PR de S001 puede solicitar la revisión independiente sin anticipar aceptación ni merge; el cierre formal de S000 y la aceptación/merge de S001 siguen sujetos a sus gates y aprobaciones correspondientes.
