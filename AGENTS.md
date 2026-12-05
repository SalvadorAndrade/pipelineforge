# PipelineForge — instrucciones del repositorio

Lee `docs/operations/checkpoint.md` y los documentos enlazados antes de continuar trabajo entre sesiones. Git es la fuente de verdad. Confirma rama, HEAD, cambios locales, checkpoint y handoff vigente antes de modificar archivos.

## Alcance y seguridad

- El comportamiento por defecto es de solo lectura.
- La autorización vigente permite cerrar S000 si sus gates y evidencias pasan; después permite implementar S001 en una rama independiente y publicar esa rama con Draft PR, además de publicar la baseline S000 en `main` si el remoto vacío sigue sin base.
- No ejecutes workflows de GitHub Actions, merges, despliegues, cambios de infraestructura, instalaciones de runners ni gastos. No inicies S002 ni cambies la visibilidad del repositorio.
- En PipelineForge v0.1.0, `IMPLEMENT` genera propuestas/diffs/planes solamente y nunca escribe en el repositorio analizado. La autorización de S001 no permite aplicar propuestas.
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
