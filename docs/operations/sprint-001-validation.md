# S001 — evidencia de entrega local

**Estado:** MVP entregado en `feature/sprint-001-functional-mvp`, preparado para revisión. No implica aceptación independiente ni merge.

## Alcance implementado

- CLI `analyze`, `propose` y `verify`; núcleo Python modular compartido con la Agent Skill.
- Discovery local de stack, pruebas y workflows; auditoría estática de GitHub Actions con evidencia/ubicación, IDs únicos, severidad, confianza, impacto, recomendación y trade-offs.
- Reglas para eventos push/PR, concurrency, cache, matrix, tiempo de tests (solo inferencia), builds/deploys, timeouts, retención, permisos, runners propios, expresiones no confiables y checks ausentes.
- Cálculo determinista por minutos redondeados por job; datos de tarifa y fecha versionados; cuotas, almacenamiento y espera quedan desconocidos hasta recibir inputs. Incluye estimación condicional de self-hosted y guía por presupuesto/criticidad.
- JSON, dashboard HTML/CSS/JS offline e interactivo, propuestas YAML solo de salida y skill canónica Codex/Claude Code.
- Fixture sintético y artefactos listos: `examples/demo-report.json`, `examples/demo-dashboard.html`, `examples/ci-proposal.yml`.

## Validación ejecutada

| Verificación | Resultado |
|---|---|
| `python -m unittest discover -s tests -v` con el entorno temporal y `PYTHONPATH=src` | 10 pruebas; todas pasaron. Incluye parser YAML, reglas, redondeo por job, unknowns, costos propios, escape/redacción y no escritura al objetivo. |
| `python -m py_compile src/pipelineforge/*.py` | Correcto. |
| CLI sobre `examples/sample-repository` | `analyze`, JSON/HTML generados; `verify` válido; `propose` generado fuera del repositorio analizado. |
| Navegador local a 390 px | Sin overflow horizontal de documento; las tablas mantienen scroll contenido. Simulador recalcó USD 56.50 con inputs declarados de demostración; guía cambió con criticidad alta. |
| Aislamiento dashboard | 0 errores de consola, 0 recursos externos, 0 nodos `<img>` creados por texto del workflow. |
| Fixture de lectura | Hashes de archivos del repo analizado no cambian tras `analyze`; escritura solicitada dentro del objetivo se rechaza. |

La cifra interactiva del navegador es una **simulación local**: 100 ejecuciones × 2 jobs × 3 minutos facturables × USD 0.01/min, más 10 GB-mes × USD 0.05 y 1 hora × USD 50. No representa consumo real ni tarifa de cuenta.

## Límites conocidos

- Solo GitHub Actions es nativo. Las claves YAML `<<` se detectan y advierten, pero no se expanden; la auditoría es estática, no valida toda la semántica de GitHub.
- El snapshot contiene runners estándar; mayores SKUs, saldo de plan y tarifa de almacenamiento requieren inputs verificados. Métricas reales no fueron consultadas; la opción CLI es explícita/read-only y limita su muestra a 100 ejecuciones. Tiempo de workflow no es minutos facturables por job.
- Las acciones en propuestas usan placeholders SHA que requieren revisión antes de ser ejecutables. No se aplica ninguna propuesta al repositorio objetivo.
- La skill única sigue el formato portable `SKILL.md`; la detección empírica en cada host depende de instalarla en la ruta local de Codex o Claude Code y no se certifica en esta entrega.
- La comparación self-hosted no puede confirmar capacidad/aislamiento/availability sin datos del operador; los costos de incidentes y reemplazo se excluyen.

## Controles de publicación

Se revisaron en local los archivos y nombres antes del commit: sin credenciales, llaves ni rutas locales; el único patrón de token hallado es una cadena deliberadamente sintética en la prueba de redacción (`tests/test_pipelineforge.py`). No hay workflows en la raíz `.github/workflows`; los workflows de fixtures están anidados bajo `examples/` y no se ejecutan desde el repositorio. No se ejecutó GitHub Actions, no se accedió a métricas autenticadas y no se usaron datos de repositorios reales de terceros.
