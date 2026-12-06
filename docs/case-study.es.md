# Caso técnico — PipelineForge

> **Tipo de evidencia:** caso de estudio de producto con fixture sintético. No describe a un cliente, no usa datos empresariales y no afirma ahorro monetario real.

## Problema

Los equipos necesitan optimizar pipelines sin sacrificar validaciones esenciales. Los nombres de workflows o el YAML por sí solos no revelan minutos facturables, cuotas incluidas, costo de espera del equipo ni calidad del aislamiento de runners propios. Una recomendación que rellena esos vacíos con ceros puede inducir una decisión insegura o incorrecta.

## Motivación y alcance

PipelineForge se diseñó como una herramienta local para ayudar a revisar GitHub Actions. El MVP no intenta operar infraestructura ni editar repositorios: descubre señales, explica reglas estáticas, modela costos con inputs visibles y produce artefactos para revisión humana.

El fixture incluido contiene dos workflows sintéticos, entre ellos casos deliberados para probar permisos amplios, eventos privilegiados y uso de runners propios con eventos de pull request. No representa una organización real.

## Decisiones de arquitectura

- **Monolito modular local:** un paquete Python, una CLI y una única implementación de reglas reducen piezas operativas.
- **Análisis estático:** evita ejecutar código no confiable y permite una revisión determinista sin runner ni servicio externo.
- **JSON como modelo compartido:** alimenta dashboard, verificación local y propuestas sin replicar decisiones.
- **Dashboard offline:** HTML/CSS/JavaScript autocontenidos; no envía el reporte a una API ni carga scripts externos.
- **Agent Skill como interfaz:** Codex y Claude Code deben invocar la misma CLI; las instrucciones no vuelven a implementar reglas.
- **Propuestas, no aplicación automática:** el equipo puede revisar runtime, permisos, comandos y reversibilidad antes de cambiar CI.

## Motor determinista y costos

Las reglas informan evidencia, severidad, confianza, impacto, recomendación y trade-offs. Los costos se calculan con inputs declarados y snapshot fechado; la facturación de una cuenta no se infiere del YAML. Los minutos por job se redondean según la regla del proveedor; cuotas privadas, almacenamiento y consumo faltantes permanecen desconocidos.

La interfaz de presupuesto es explícitamente una simulación: cambia valores locales y no escribe al reporte ni consulta billing. La comparación self-hosted incluye hardware, energía y mantenimiento si se aportan; no reduce el costo de operación a cero porque los minutos GitHub no tengan cargo.

## Seguridad y privacidad

- El parser restringe tipos YAML y trata el contenido del repositorio como entrada no confiable.
- El acceso se confina al root local; enlaces simbólicos externos se limitan.
- No se ejecutan workflows, scripts, tests ni shell del repositorio analizado.
- La salida escapa contenido HTML y redacta cadenas con apariencia de secreto.
- Los artefactos se guardan fuera del repositorio objetivo.
- Las reglas son asesoría estática: no garantizan el comportamiento en runtime.

## Integración con agentes

La skill canónica `skills/pipelineforge/SKILL.md` presenta el flujo seguro y los límites; el núcleo ejecutable sigue siendo `pipelineforge`. El formato y las rutas host están documentados para Codex y Claude Code. No se afirma discovery empírico en instalaciones host específicas.

## Desarrollo Spec-Driven

SpecForge Core v0.1.0 organiza requisitos, especificaciones, criterios, tareas, evidencia, reviews y gates. CACCP conserva checkpoint y handoff recuperables. La evaluación técnica del MVP registró la suite existente con 10/10 pruebas y validaciones locales de instalación, JSON, HTML, parser y comportamiento de solo lectura. Es evidencia de este proyecto, no un benchmark de productividad.

La gobernanza de cierre permanece distinta de la publicación para revisión: G3 aplica al cierre de sprint, exige evidencia y review independiente, y no se sustituye con la autoevaluación de quien implementó. La rama de trabajo y el Draft PR son superficies para revisión, no señal de merge o release.

## Resultados comprobados y no comprobados

**Comprobado en el proyecto:** reportes JSON y dashboard se generan desde el mismo análisis; el fixture contiene dos workflows; la CLI puede generar, verificar y proponer artefactos; la validación registrada no ejecutó Actions ni modificó el fixture.

**No comprobado:** ahorro real, ROI, mejora de lead time en producción, compatibilidad empírica de descubrimiento de skill en cada host, costo total de infraestructura propia y exactitud de billing de una cuenta concreta. No se presentan porcentajes de ahorro ni métricas empresariales.

## Trade-offs y aprendizajes

El análisis estático es seguro y rápido, pero no modela todas las expresiones ni la semántica de GitHub Actions. Un snapshot reproducible de precios mejora transparencia, pero envejece y requiere revisión. Las recomendaciones de runners propios deben priorizar aislamiento y amenaza antes del costo. La automatización aporta valor cuando deja visibles los inputs desconocidos y mantiene la decisión final con el equipo.

## Limitaciones

GitHub Actions es el único proveedor nativo. Merge keys se detectan, pero no se expanden. Large runners, cuotas y storage necesitan datos adicionales. La propuesta YAML requiere selección humana de runtime y comandos. El caso no es una referencia de cliente ni un resultado de producción.
