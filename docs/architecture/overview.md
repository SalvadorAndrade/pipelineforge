# PipelineForge — arquitectura v0.1.0

**Decisión de S000:** monolito modular local; Python 3.11+; núcleo compartido por CLI y Agent Skill; GitHub Actions como primer proveedor nativo. Esta arquitectura apunta al MVP con el menor número de piezas operables.

## Forma de entrega

- CLI Python sobre biblioteca estándar (`argparse`, `pathlib`, `json`, `html`, `unittest`).
- Un paquete `pipelineforge` contiene discovery, parseo, reglas, costos, diseño y reportes; módulos son límites de código, no servicios ni plugins.
- PyYAML 6.0.4 es la única dependencia de ejecución: un parser mantenido y seguro es preferible a implementar YAML propio. El loader simple solo construye mapas/listas/escalars; se limitan tamaño y estructura, se detectan claves duplicadas y se rechazan tags de objetos Python. Las claves de merge `<<` se marcan porque no se expanden. PyYAML declara licencia MIT ([fuente del proyecto](https://github.com/yaml/pyyaml/)).
- Dashboard como HTML, CSS y JavaScript nativos autocontenidos. Skill bajo `skills/pipelineforge/SKILL.md`; Codex y Claude Code invocan la misma CLI/núcleo.
- Sin base de datos, backend permanente, Docker obligatorio, CDN, MCP server, infraestructura ni framework web.

## Camino de datos

1. Enumerar archivos relevantes bajo el root y detectar stack, tests y workflows sin ejecutar comandos ni código del repositorio objetivo.
2. Leer Actions YAML como input no confiable; limitar tamaño, confinar rutas, registrar archivo y línea cuando el parser lo permita y no seguir symlinks fuera del root.
3. Ejecutar reglas deterministas; los hallazgos diferencian hecho, inferencia y recomendación, con ID estable, evidencia, confianza, impacto, trade-offs y reversión aplicable.
4. Usar métricas de GitHub solo si el operador solicita acceso read-only autorizado. Sin ellas, uso histórico queda desconocido; entradas y escenarios hipotéticos se etiquetan como estimados o simulados.
5. Calcular costos con inputs declarados y snapshots fechados. No completar con cero los datos desconocidos. Incluir mantenimiento, espera y operación propia cuando existan datos.
6. Derivar JSON y dashboard del mismo modelo. Escapar todo texto de repositorios y omitir secretos detectables; el reporte no hace solicitudes de red.
7. `IMPLEMENT` en v0.1.0 significa generar una propuesta/diff/plan revisable solamente. No escribe en repositorios analizados. `VERIFY` valida artefactos localmente sin ejecutar workflows.

## Decisiones y límites

| Decisión | Motivo | Consecuencia aceptada |
|---|---|---|
| Monolito modular y una sola implementación | Entrega rápida, instalación y depuración simples | Límites internos claros sin framework de plugins |
| Solo Actions nativo en v0.1.0 | Mantener útil y acotado el primer MVP | Otros proveedores quedan fuera |
| Skill como interfaz del núcleo | Evitar lógica duplicada en Codex/Claude | Ambas superficies necesitan Python/CLI disponible |
| Propuestas sin escritura automática | Evitar cambios accidentales al CI objetivo | Aplicación de diffs queda para versión posterior |
| Offline y sin servicios | Costo cero y control local de datos | Métricas de cuenta son una opción explícita |
| Público desde el inicio | Decisión autorizada por Product Owner para distribución open source/portafolio | Todo commit debe superar revisión de privacidad y secretos |

## Decisión S005 — motor de diseño profesional

S005 extiende el mismo monolito modular y el reporte existente con `pipeline_design.py`; Discovery sigue siendo inventario estático y la CLI es su única interfaz ejecutable. No se agrega servicio, API de IA, base de datos ni dependencia de runtime. El diseño usa la configuración S004 si existe y conserva unknowns cuando falten datos. Los jobs, ambientes y workflows son propuestas; no se ejecuta código del objetivo ni se generan despliegues ejecutables sin contratos confirmados. El HTML reutiliza el dashboard existente y escapa los datos mediante su serializador seguro. Los tres arquetipos son comparaciones deterministas; presupuesto insuficiente no elimina controles obligatorios.

La matriz técnica de S005 y su evidencia están en [sprint-005-acceptance-matrix.md](../operations/sprint-005-acceptance-matrix.md) y [sprint-005-validation.json](../operations/sprint-005-validation.json). La sección de roadmap anterior se conserva como registro histórico de Foundation.

## Amenazas y controles esenciales

El repositorio inspeccionado puede contener YAML malicioso, rutas engañosas y cadenas que parezcan secretos. El analizador no evalúa expresiones, shell, acciones ni workflows; confina paths, limita input, no escribe en el objetivo, escapa HTML y no copia valores secretos al reporte. Las reglas de permisos, eventos no confiables y runners propios son recomendaciones con evidencia y límites, nunca cambios automáticos. Las propuestas incluyen trade-offs y no sacrifican validaciones críticas solo para ahorrar.

## Roadmap aprobado

| Sprint | Entrega |
|---|---|
| S000 — Discovery & Architecture | Discovery, decisiones, riesgos, aceptación y plan; cerrado antes de S001 |
| S001 — Functional MVP | CLI, núcleo, análisis estático Actions, costos/escenarios, propuestas, JSON, dashboard offline y Skill; validación local de comportamiento y seguridad |
| S002 — Validation, Portfolio & Release | Validación restante, documentación/portfolio, empaquetado y decisión de release; no autorizado en esta tarea |
