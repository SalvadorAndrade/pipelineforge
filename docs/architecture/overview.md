# Arquitectura propuesta

**Estado:** propuesta de Sprint 000; no es implementación ni autoriza tareas de Sprint 001.

## Decisión de alto nivel

Aplicación local, sin backend ni base de datos, en Python 3.11+. CLI con `argparse`, núcleo importable bajo `src/pipelineforge/`, JSON como contrato principal y HTML estático offline generado a partir del mismo modelo de reporte. Las operaciones sobre el repositorio inspeccionado son de solo lectura por defecto.

### Módulos

| Módulo | Responsabilidad |
|---|---|
| `discovery` | Inventario acotado de archivos y señales de stack; nunca ejecuta código del objetivo. |
| `providers/github_actions` | Parseo estático de workflows y extracción con archivo/línea. |
| `rules` | Reglas puras con IDs/versiones y hallazgos tipados; sin acceso a red ni escritura. |
| `github_metrics` | Adaptador opcional de lectura usando `gh` o API autorizada; paginación y timeout acotados; ausencia no bloquea análisis estático. |
| `costs` | Fórmulas deterministas y snapshots editables de tarifas; consume métricas observadas o entradas declaradas. |
| `quality` | Selección de validaciones según stack, criticidad y ciclo de cambios. |
| `design` | Comparación de Economy, Balanced, Performance, Self-hosted y Hybrid con límites de decisión explícitos. |
| `report` | JSON y renderer HTML sin red; escape/sanitización en límites de confianza. |
| `cli` | Orquestación de comandos `discover`, `audit`, `design`, `optimize`, `report`, `verify`; `implement` separado y con aprobación de alcance. |

La CLI no duplica análisis: llama al paquete del núcleo. La Agent Skill dirige el flujo del agente, carga referencias progresivamente y puede ejecutar la misma CLI; no repite reglas ni cálculos.

## Stack y dependencias

- Python 3.11+ para el producto. Está disponible Python 3.12.13 local. SpecForge requiere Python 3.12, condición de la herramienta de proceso, no del runtime del producto.
- `argparse`, `pathlib`, `json`, `dataclasses`, `html`, `unittest` y logging estructurado de biblioteca estándar.
- **Dependencia propuesta: PyYAML** para parsear GitHub Actions con una gramática mantenida y `SafeLoader`; construir un parser YAML propio debilitaría corrección y seguridad. Limitar tamaño de archivos, tratar YAML de input como no confiable y no construir objetos Python. Confirmar versión y licencia antes de Sprint 001.
- Sin base de datos, frontend framework, runtime JS externo, Docker requerido ni dependencias de servicio. El HTML embebe CSS/JS mínimos propios.

## Layout objetivo

```text
pipelineforge/
├── src/pipelineforge/          # CLI + único núcleo ejecutable
│   ├── providers/github_actions/
│   ├── rules/                  # código determinista versionado
│   ├── costs/
│   ├── quality/
│   └── report/
├── skills/pipelineforge/       # SKILL.md + referencias breves, no lógica duplicada
├── data/pricing/               # snapshots de fuentes y fecha de consulta
├── schemas/                    # JSON Schema de resultados/entradas
├── examples/                   # fixtures sintéticos y reportes demostrativos
├── tests/                      # unittest, fixtures seguros y offline
├── docs/{architecture,planning,research,operations}/
├── pyproject.toml
├── AGENTS.md
├── README.md
├── README.en.md
└── LICENSE
```

No crear una segunda carpeta `scripts/` con reglas de negocio. Si la Skill requiere un ejecutable, se invoca `python -m pipelineforge` después de instalación; un wrapper futuro solo resolverá el entorno y no contendrá análisis.

## Flujo de datos

1. Descubrir archivos mediante allowlist de manifiestos/workflows y límites de tamaño, sin seguir enlaces fuera del root.
2. Parsear YAML en modo seguro; asociar cada señal a ruta y ubicación cuando sea posible.
3. Ejecutar reglas deterministas sobre un modelo inmutable; emitir hallazgos con `id`, `evidence`, `severity`, `confidence`, `impact`, `recommendation`, `estimated_savings`, `tradeoffs`, `rollback` y etiqueta (`confirmed|inference|recommendation`).
4. Incorporar métricas reales solo con fuente autorizada y fecha; de lo contrario, marcar consumos desconocidos o simulados.
5. Producir JSON y luego renderizar HTML escapando texto y atributos. No enviar contenido a red. Omitir o redactar valores que parezcan secretos antes de almacenar/mostrar.
6. `IMPLEMENT` solo transforma una propuesta a diff revisable; la aplicación local futura exige autorización explícita, rutas permitidas, verificación de hashes de entrada, backup/reversión y confirmación. Nunca gestiona infraestructura.

## Modos y límites

- `DISCOVER`: inventario local sin mutaciones.
- `AUDIT`: análisis estático y límites de cobertura.
- `DESIGN`: propuesta proporcional a información disponible; pregunta solo por los datos faltantes que cambian la decisión.
- `OPTIMIZE`: compara escenarios y métricas de costo/calidad/tiempo.
- `IMPLEMENT`: bloqueado salvo autorización explícita y acotada; revisión previa obligatoria.
- `VERIFY`: valida propuestas y archivos locales sin ejecutar workflows.
- `report`: genera salida portable desde un snapshot; no consulta red.

No ejecutar `make`, scripts de instalación, workflows, builds o pruebas del proyecto objetivo durante análisis. GitHub Actions puede ejecutar código aportado por usuarios y su uso en repositorios privados puede consumir saldo incluido y luego facturarse; cualquier integración de PipelineForge sigue siendo solo lectura, acotada y opcional.

## Costos

Snapshots de precios tendrán proveedor, SKU, tarifa, moneda, unidad, URL de fuente, `effective_from`, `queried_at` y licencia/nota de uso cuando aplique. El cálculo separa minutos medidos y redondeo por job, cuotas/saldo incluido, almacenamiento, artefactos, costo incremental de infraestructura, mantenimiento, energía y espera de desarrolladores. Si falta tarifa o métrica, entregar `unknown` o rango con supuestos declarados; no rellenar con cero.

No se fija una tarifa en el código ni se asume que `self-hosted` es gratis. La documentación de precios se revalida antes de cada snapshot; los resultados guardan una copia identificable para reproducibilidad.

## Threat model resumido

Entradas de repositorio y YAML son no confiables. Tratar paths, nombres, etiquetas, README y valores de workflow como datos; confinar rutas al root; rechazar symlinks escapantes; poner límites a archivos y respuesta API; nunca evaluar expresiones, interpolar shell ni correr acciones. Reducir secretos por omisión. Reportes son potencialmente compartibles: sanitizar antes de HTML/JSON y no incluir environment files, tokens ni valores de secretos. Las recomendaciones sobre runners y permisos son advisory, muestran evidencia y trade-offs, y nunca aplican cambios por sí solas.

## Distribución de Agent Skill

Un único `skills/pipelineforge/SKILL.md`, con frontmatter `name`/`description` y referencias cargadas bajo demanda. Codex admite skills con `SKILL.md` y recursos; Claude Code admite skills de sistema de archivos con `SKILL.md` en rutas personales o de proyecto. Las rutas de descubrimiento del host difieren, pero el contenido y motor no se bifurcan. En Sprint 003 se comprobarán las instrucciones actuales y descubrimiento local en ambos, sin afirmar compatibilidad empírica antes de esa verificación.

## Decisiones / trade-offs

1. **Local-first Python** — simple instalación y control de datos; lectores de YAML necesitan una dependencia pequeña.
2. **JSON canónico + HTML renderer** — reportes procesables y presentación portable; ambos deben derivar del mismo modelo para evitar divergencia.
3. **Estático por defecto; métricas opcionales** — menor permiso y seguro ante código no confiable; menos precisión de tiempos/costo sin acceso API.
4. **GitHub Actions primero** — implementable dentro del MVP; evita prometer paridad no validada en otros proveedores.
5. **Skill más CLI** — la Skill funciona como interfaz de tarea; el CLI garantiza cálculos repetibles. No instalar un agente MCP ni backend para un flujo local.
