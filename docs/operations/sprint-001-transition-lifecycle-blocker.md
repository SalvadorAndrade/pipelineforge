# Bloqueo del historial de transiciones — S001

## Resultado observado

El plan S001 r4 y el bundle actual son válidos; `trace audit` devuelve READY. Una transición canónica de sprint `proposed -> planned` se evaluó con `PREVIEW_VALID`, pero la aplicación oficial `specforge sprint transition --apply` devolvió `STALE` con `canonical transition history changed since preview`; no se escribió ningún evento y el historial S001 permanece sin cambios.

## Causa en SpecForge Core v0.1.0

En `src/specforge/sprint_engine.py`, `preview_transition` reconstruye `canonical_events` leyendo todos los `*.json` bajo `.specforge/records/transitions/` y compara ese conjunto completo con el historial `transition_events` del bundle. El repositorio ya contiene las transiciones históricas de S000.

El bundle S001 debe limitarse a sus eventos; añadirle eventos S000 para satisfacer esa comparación tampoco es válido, porque `derive_states` evalúa esos eventos contra el plan y las tasks S001, lo que genera eventos de entidades fuera del sprint evaluado. No existe un filtrado por sprint que permita reconciliar ambas restricciones en la interfaz oficial v0.1.0.

No se modificó el Core ni se escribió un evento alternativo. No se puede registrar legítimamente el progreso canónico de S001 hasta que el flujo oficial permita separar el historial por sprint o el mantenedor proporcione una corrección compatible.

## Consecuencia

G3 S001 `pre_close` permanece bloqueado por la falta de aceptación/reviews y el estado de sprint `proposed`. No se realiza cierre S001, inicio S002 ni merge del PR #1. El error de transición y el resultado G3 están disponibles en los artefactos operativos de S001.
