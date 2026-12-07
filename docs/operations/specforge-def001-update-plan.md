# Plan mínimo de actualización tras DEF-001

**Estado actual reportado por el Product Owner:** SpecForge Sprint 008 tiene una versión candidata con CACCP híbrido y assurance proporcional DC-046. DEF-001 (transiciones multi-sprint) y DEF-002 (agregación de trazabilidad) están registrados para Sprint 009 y aún no corregidos. Esta preparación no instaló ni verificó esa candidata y no cambia el historial canónico.

## Cuando exista una corrección oficial publicada

1. Confirmar que el release oficial cierra DEF-001 y, si corresponde, DEF-002; fijar versión/tag y commit inmutables y verificar su procedencia. No consumir una candidata mutante.
2. Instalar esa versión en un entorno Python temporal e aislado, no en el entorno operativo ni en el repo analizado. Comparar `specforge --version`, commit del framework y schemas antes de migrar.
3. Crear una rama de recuperación desde el HEAD vigente y conservar checkpoint, handoff y directorio de records como respaldo Git; no reescribir ni renumerar records.
4. Recuperar con CACCP híbrido (`restore`, `context-audit`) en modo lectura. Confirmar que cada handoff/checkpoint vincula commits y evidencias esperadas; resolver stale refs mediante nuevas revisiones append-only, no editando registros históricos.
5. Usar el API oficial para reproducir primero el caso mixto S000/S001: el bundle S001 debe incluir únicamente su historial de sprint y el almacenamiento debe permitir validar el log global sin cruzar entidades. Exigir preview y apply con idéntico fingerprint, evento persistido, replay válido y sin `STALE`.
6. Reevaluar trace con el bundle S001: unión de SPEC task-scoped, CA obligatorias, tres EVD r4 y reviews reales. Confirmar `trace audit READY`, luego transiciones task/sprint en orden, G3 `pre_close`/`final_close` READY, y `context-audit READY`.
7. Solo después de las decisiones humanas y los controles de GitHub, reconsiderar merge. No iniciar S002 automáticamente ni cambiar release/tag en esta actualización.

## Condición de salida

No migrar si el release no está publicado/inmutable, si el reproducible multi-sprint falla, si CACCP deja referencias obsoletas o si el framework exige alterar registros. Mantener la rama y PR actuales como evidencia recuperable y reportar la diferencia al mantenedor.
