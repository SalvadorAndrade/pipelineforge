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
- Los SHA de las acciones oficiales se fijaron a commits inmutables comprobados; las propuestas genéricas aún exigen escoger runtime y comandos del proyecto analizado. No se aplica ninguna propuesta al repositorio objetivo.
- La skill única sigue el formato portable `SKILL.md`; la detección empírica en cada host depende de instalarla en la ruta local de Codex o Claude Code y no se certifica en esta entrega.
- La comparación self-hosted no puede confirmar capacidad/aislamiento/availability sin datos del operador; los costos de incidentes y reemplazo se excluyen.

## Controles de publicación

Se revisaron en local los archivos y nombres antes del commit: sin credenciales, llaves ni rutas locales; el único patrón de token hallado es una cadena deliberadamente sintética en la prueba de redacción (`tests/test_pipelineforge.py`). No hay workflows en la raíz `.github/workflows`; los workflows de fixtures están anidados bajo `examples/` y no se ejecutan desde el repositorio. No se ejecutó GitHub Actions, no se accedió a métricas autenticadas y no se usaron datos de repositorios reales de terceros.

## Propuesta YAML y referencias inmutables

Los SHA generados para `actions/checkout`, `actions/setup-python` y `actions/setup-node` corresponden respectivamente a `v7.0.1` (`3d3c42e5aac5ba805825da76410c181273ba90b1`), `v7.1.0` (`6d4fd22b20465ccc0f7354476588e8df7c9ca0e0`) y `v7.2.0` (`8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce`). Se consultaron las referencias de tag y commits de los repositorios oficiales de GitHub Actions el 2026-12-05; GitHub reportó commits verificados. Fuentes: [checkout v7.0.1](https://github.com/actions/checkout/commit/3d3c42e5aac5ba805825da76410c181273ba90b1), [setup-python v7.1.0](https://github.com/actions/setup-python/commit/6d4fd22b20465ccc0f7354476588e8df7c9ca0e0), [setup-node v7.2.0](https://github.com/actions/setup-node/commit/8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce).

`examples/ci-proposal.yml` fija Python 3.11, instalación local y el comando `unittest` de este repositorio. La propuesta no se ejecutó como workflow. Las propuestas genéricas de `pipelineforge propose` mantienen pendientes el runtime y los comandos específicos del proyecto analizado; el parser no los infiere ni afirma que estén validados.


## Revisión final focalizada

- La suite existente se ejecutó tras fijar SHA en el generador: 10/10 pruebas pasan; `py_compile` pasa.
- Instalación temporal con Python 3.12 y dependencias del `pyproject.toml`: éxito. En el paquete instalado, `analyze`, `verify` y `propose` terminaron correctamente; los tres outputs se escribieron fuera del fixture y el reporte conserva `target_repository_modified: false`.
- `examples/ci-proposal.yml` y la propuesta producida por CLI parsean como YAML y usan SHA completos de 40 hexadecimales. El ejemplo específico de PipelineForge fija Python 3.11, `pip install .` y unittest; no se ejecutó como GitHub Actions.
- Coste focalizado: 1.1 minutos/job × 3 jobs/run × 2 runs redondea a 12 minutos facturables; gross estimado: Linux slim USD 0.024, Linux x64 USD 0.072, Linux ARM USD 0.060, Windows x64 USD 0.120, Windows ARM USD 0.096 y macOS USD 0.744. Con cuota privada desconocida el neto sigue `null`; runner estándar público da neto USD 0. El cálculo no consulta billing ni describe una factura real. Los self-hosted siguen `unknown` sin inputs operativos y con cargo de minutos GitHub USD 0.
- El host dispone de Codex CLI 0.159.3 y Claude Code 2.1.312. La skill canónica `skills/pipelineforge/SKILL.md` usa frontmatter y flujo compartido; no se instaló en los directorios de cada host, así que la detección/ejecución dentro de ambos agentes no queda empíricamente certificada.
- Se consultaron tags y commits en los repos oficiales: checkout v7.0.1 `3d3c42e5aac5ba805825da76410c181273ba90b1`, setup-python v7.1.0 `6d4fd22b20465ccc0f7354476588e8df7c9ca0e0`, setup-node v7.2.0 `8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce`; GitHub reportó firmas verificadas. No se consultaron métricas reales ni se ejecutaron workflows.

- Tras actualizar el snapshot de precios, se reinstaló el paquete en un target temporal con las dependencias ya disponibles; se confirmó `ubuntu-slim` a USD 0.002/min y se repitieron `analyze`, `verify` y `propose` sin modificar el fixture.
