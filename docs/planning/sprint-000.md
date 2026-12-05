# Sprint 000 — Discovery y arquitectura

**Estado:** entregables preparados; plan S000 guardado en el registro canónico como `proposed`, sin aceptación ni cierre formal; gate G0 bloqueado por visibilidad; Sprint 001 no autorizado.

## Identidad y objetivo

PipelineForge, de Maginova Lab, es una Agent Skill y herramienta local para analizar CI/CD con criterios de costos, seguridad, calidad, disponibilidad y velocidad. Autor: Salvador Martínez Andrade. Licencia MIT. Versión objetivo v0.1.0. Tagline: “Build smarter pipelines. Spend less. Ship faster.” Presupuesto adicional autorizado: USD 0. Repositorio previsto: `https://github.com/SalvadorAndrade/pipelineforge`.

El producto debe operar sobre repositorios locales de cualquier lenguaje. v0.1.0 ofrece soporte nativo a GitHub Actions; métricas de GitHub son opcionales y requieren acceso autorizado. Sin acceso a métricas, el análisis estático declara sus límites.

## Evidencia y estado inicial

- **Verificado:** el directorio de trabajo empezó vacío y sin `.git` ni `AGENTS.md`.
- **Verificado:** se inicializó Git local en `main`; se configuró `origin` al repositorio solicitado. El remoto no anuncia `HEAD` ni refs, por lo que no hay commit para traer y no se ejecutó `git pull`.
- **Verificado:** GitHub informa que `SalvadorAndrade/pipelineforge` es **público**, aunque el brief pide visibilidad inicial **privada**. No se cambia la visibilidad ni se sube este trabajo.
- **Verificado:** no hay acceso a métricas históricas de Actions que pueda usarse en esta fase. `gh` está instalado, pero no se consultaron datos de ejecución ni se iniciaron workflows.
- **Verificado:** Python 3.12.13, Python 3.9.6, Node.js 25.7.0, npm 11.10.1, Git 2.50.1 y GitHub CLI 2.87.3 están disponibles. `claude` y `codex` existen en PATH. No se encontró `actionlint` ni `shellcheck`.
- **Verificado:** SpecForge Core v0.1.0 se recuperó desde el tag `v0.1.0`, commit `3129e4f6f0ff7c98617d803f8213039d31a9cb95`. Se ejecutó en un entorno temporal Python 3.12.13 con dependencias del lock de SpecForge; el checkout del framework no se modificó.
- **Inferencia:** dada la finalidad de CI/CD, PipelineForge tendrá impacto de riesgo moderado: una recomendación incorrecta puede debilitar controles o elevar costos. Hallazgos sobre permisos, secretos, código no confiable y despliegue deben tener rutas de escalamiento y confianza explícita.

## Gates de readiness

| Gate | Estado | Evidencia / condición |
|---|---|---|
| G0 Discovery | `BLOCKED` | SpecForge encontró la discrepancia explícita de visibilidad privada solicitada frente a la pública observada. Resolverla antes de cualquier publicación o sincronización. |
| G1 Arquitectura | `READY` | SpecForge valida identidad, perfil, estado y manifiesto. Esto solo indica que la entrada arquitectónica es consistente; no aprueba implementación ni concede permisos. |
| G2 Implementación | `BLOCKED` | Sprint 001 aún no está autorizado. No se inició implementación. |
| Readiness general | No listo para publicar | No hay HEAD inicial ni visibilidad alineada. |

Un gate listo no otorga permisos. La autorización vigente se limita a Sprint 000 según [autorización registrada](../operations/authorization-sprint-000.md).

## Alcance del MVP v0.1.0

### Incluido

- Modos: `DISCOVER`, `AUDIT`, `DESIGN`, `OPTIMIZE`, `IMPLEMENT` y `VERIFY`; salida de reporte mediante `report`.
- Detección de stack, estructura, manifests de dependencias, pruebas, ambientes, hosting y workflows locales, sin ejecutar repositorios inspeccionados.
- Auditoría estática de GitHub Actions: eventos, `push`/`pull_request`, cancelación/concurrency, jobs, matrices, cachés, artefactos, permisos, timeouts, pruebas, builds, despliegues y runners persistentes.
- Opción de consultar métricas históricas por GitHub CLI/API con permiso de lectura, límites de tiempo/paginación y declaración de cobertura. En ausencia de ello, etiquetar el resultado como análisis estático.
- Motor determinista de costos con tarifas editables, moneda, fuente, vigencia y fecha de consulta; distinguir costo facturado, estimado, simulado e incremental.
- Escenarios: actual, Economy, Balanced, Performance, Self-hosted e Hybrid; presentar costo, tiempo de espera, cobertura y trade-offs.
- Reglas de calidad proporcionales al perfil y criticidad del repositorio.
- JSON estructurado y dashboard HTML offline autocontenido, interactivo, responsive y accesible.
- Propuestas/versionado de cambios con vista previa. La escritura de workflows requiere autorización explícita y rutas acotadas; no se ejecuta ni despliega.
- Skill única `SKILL.md` portable; el motor y sus reglas viven en un solo paquete Python.

### Excluido

- Soporte nativo para GitLab CI, Jenkins, Azure Pipelines, Woodpecker u otros proveedores.
- Ejecución de pruebas, código o workflows del repositorio objetivo durante análisis.
- Cambios en hosting, secretos, permisos de cuenta, infraestructura, runners o facturación.
- Push, merge, despliegue, publicación o cambio de visibilidad.
- Backend permanente, base de datos, Docker obligatorio, servicios pagos o dependencia de CDNs.
- Recomendación automática de reducir cobertura o controles críticos solo para ahorrar.

## Criterios de aceptación del producto

1. Cada comando realiza descubrimiento, análisis o simulación local sin ejecutar código inspeccionado ni modificar el repositorio objetivo por defecto.
2. La auditoría detecta reglas priorizadas del alcance y para cada hallazgo emite ID estable, evidencia, archivo/línea, severidad, confianza, impacto, recomendación, ahorro calculable, trade-offs y reversión cuando aplique.
3. Los hallazgos separan hechos comprobados, inferencias y recomendaciones, e informan cobertura y limitaciones.
4. El cálculo de costos es reproducible, conserva moneda y procedencia/versionado de tarifas y no inventa consumos o precios cuando faltan datos.
5. Los escenarios de optimización comparan costos y calidad/tiempo; no favorecen self-hosted por el mero hecho de que GitHub no cobre minutos por esos runners.
6. El HTML funciona sin red, no usa CDNs, sanitiza contenido derivado del repositorio y no expone secretos.
7. El simulador recalcula localmente al cambiar presupuesto, frecuencia, duración, tarifa, capacidad propia y perfil.
8. `IMPLEMENT` presenta una vista previa y limita toda escritura a la autorización explícita y las rutas aprobadas.
9. Los controles de calidad recomendados dependen del stack, criticidad y etapa del ciclo de vida, y preservan controles críticos.
10. La Skill y CLI consumen el mismo núcleo; los archivos de Skill no contienen una segunda versión del motor.
11. La suite local verifica casos sintéticos representativos, ataques de path/sanitización y escenarios de costo; no se requiere GitHub Actions para aceptar v0.1.0.
12. Documentación bilingüe, ejemplo real reproducible, limitaciones y estado de release reflejan evidencia ejecutada, no claims no demostrados.

## Riesgos y tratamiento

| Riesgo | Tratamiento / criterio de salida |
|---|---|
| Acciones facturables o ejecución de código no confiable | No workflows del proyecto PipelineForge sin autorización; analizar estáticamente; límites explícitos al acceso GH. |
| Falso positivo/negativo en sintaxis GitHub Actions | Parser YAML seguro, reglas deterministas, evidencia y confianza; fixtures por regla; lenguaje de recomendación revisable. |
| Tarifas o políticas que cambian | Tarifas como datos con fuente y timestamp; revalidar antes de estimar cada proveedor; el cálculo permanece reproducible con su snapshot. |
| HTML refleja secretos del repositorio | Filtrado/mascarado con pruebas adversariales antes de incrustar; no registrar valores. |
| Métricas insuficientes o sin acceso | Reporte estático con cobertura explícita y escenarios etiquetados; sin inferir datos históricos. |
| Self-hosted mueve costos a operación y riesgo | Incluir hardware incremental, electricidad, administración, espera, aislamiento y disponibilidad; nunca recomendar ejecución de PR no confiable en producción. |
| Divergencia Codex/Claude al instalar Skill | Un único contenido Agent Skills estándar; instaladores/copias finas por rutas host. Validar descubrimiento empírico en Sprint 003, sin afirmar paridad antes. |
| Repositorio GitHub público cuando se pidió privado | No subir artefactos ni cambiar visibilidad; obtener resolución explícita antes de push/publicación. |

## Roadmap y readiness de inicio

### Sprint 000 — Discovery y arquitectura — actual

Discovery, investigación acotada, arquitectura, riesgos, criterios y preparación del plan. Cierre: artefactos validados por SpecForge, discrepancias registradas y cero acciones externas.

### Sprint 001 — Core Engine y Agent Skill — requiere autorización posterior

Motor de discovery/auditoría estática, reglas GitHub Actions, esquema de hallazgos, precios versionados, CLI local y Skill inicial. Aceptación: criterios 1–5 y 8–10 con casos sintéticos; sin workflows de CI.

### Sprint 002 — Dashboard y diseño — requiere autorización posterior

HTML offline, simulador, comparación de escenarios, perfiles de calidad/infraestructura y generación de propuestas. Aceptación: criterios 6–7 con sanitización, accesibilidad básica y cálculos reproducibles.

### Sprint 003 — Validación y release — requiere autorización posterior

Validación funcional y seguridad proporcional, verificación de instalación Codex/Claude Code, documentación bilingüe, ejemplo, licencia, empaquetado y preparación de v0.1.0. Publicación/visibilidad requieren autorización aparte.

**Siguiente actividad propuesta:** resolver la visibilidad esperada del repositorio y autorizar explícitamente Sprint 001; hasta entonces el estado permanece en checkpoint de cierre de Sprint 000.
