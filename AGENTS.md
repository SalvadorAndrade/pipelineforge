# PipelineForge — instrucciones del repositorio

Lee `docs/operations/checkpoint.md` y los documentos enlazados antes de continuar trabajo entre sesiones. Git es la fuente de verdad. Confirma rama, HEAD, cambios locales, checkpoint y handoff vigente antes de modificar archivos.

## Alcance y seguridad

- El comportamiento por defecto es de solo lectura.
- Sprint 000 autoriza discovery, investigación acotada, arquitectura, criterios y planificación. No autoriza implementación de Sprint 001.
- No ejecutes workflows de GitHub Actions, despliegues, cambios de infraestructura, instalaciones de runners, push, merge, publicación ni gastos.
- `IMPLEMENT` requiere autorización explícita y limitada a archivos/rutas y objetivo revisables. Nunca equivale a autorización para infraestructura o despliegue.
- No uses secretos, credenciales ni datos confidenciales. No incluyas valores sensibles en JSON o HTML.
- Etiqueta hechos, inferencias, simulaciones y recomendaciones. Conserva evidencia verificable, procedencia y límites.
- No borres ni reemplaces cambios locales. No avances a otro sprint sin autorización explícita.

## Calidad de trabajo

- Favorece ejecución local, determinista y sin servicios permanentes.
- Prefiere Python 3.11+ y biblioteca estándar. Añade dependencias solo con justificación específica y revisión de licencia.
- Mantén un único núcleo ejecutable; la Agent Skill es una interfaz de instrucciones, no una segunda implementación.
- Adapta las validaciones a riesgo, contexto y criticidad. No retires controles esenciales por costo.
- Persiste decisiones y evidencia en los artefactos canónicos; checkpoint y handoff no amplían permisos.

## Continuidad

Consulta `.specforge/context/current.json`, ejecuta `specforge restore --json` y `specforge context-audit --json` cuando la CLI esté disponible. Verifica referencias antes de reanudar. Distingue evidencia ejecutada, verificada, reportada y pendiente.
