# Autorización — reconciliación arquitectónica y entrega MVP

**Fuente:** solicitud del Product Owner recibida el 2026-12-04. Este registro conserva alcance y procedencia; no autentica la identidad fuera del contexto de esta sesión. La declaración estructurada está en `authorization-architecture-reconciliation.json`.

## Decisiones aceptadas

- La visibilidad pública del repositorio desde el inicio es intencional; no se autoriza cambiarla.
- Arquitectura v0.1.0: monolito modular local, Python 3.11+, dependencias mínimas, sin base de datos, backend, Docker obligatorio ni infraestructura, dashboard nativo offline, un núcleo compartido, GitHub Actions primero.
- En v0.1.0 `IMPLEMENT` solo genera propuestas, YAML, diffs y planes; no modifica repositorios inspeccionados.
- Roadmap: S000 Discovery & Architecture, S001 Functional MVP, S002 Validation, Portfolio & Release.

## Alcance autorizado

1. Cerrar S000 solo tras satisfacer sus condiciones de aceptación, Readiness Gates, evidencia, integridad CACCP y revisión de publicación.
2. Después, implementar S001 en una rama separada, validar localmente lo necesario y publicar solo esa rama. Crear Draft PR hacia `main` si existe una base válida.
3. Se autorizan los cambios del producto y artefactos de proceso necesarios para los objetivos descritos en el brief adjunto de reconciliación.

## Límites

- Presupuesto adicional: USD 0. Sin compras, servicios, infraestructura, runners remotos ni despliegues.
- No ejecutar GitHub Actions. Confirmar ausencia de workflows que disparen antes de cada push/PR.
- No merge, no S002, no cambio de visibilidad, no secretos de producción y no cambios en repositorios objetivo.
- Acceso a métricas GitHub solo opcional/read-only cuando el operador lo solicite y tenga autorización; no extraer datos privados en esta tarea.
- La publicación depende de confirmar que los artefactos públicos no contengan secretos, datos personales, rutas/configuración local sensible o material de terceros no autorizado.

## Estado de autorización

`authenticity: reported_in_session`; `effective_permission: not independently verified`. Esta declaración documenta la petición y no sustituye permisos técnicos de GitHub. Las acciones externas autorizadas son solo push de `main` para baseline S000 y push de rama S001 con Draft PR.
