# Prompts para PipelineForge

Estos prompts solo describen tareas disponibles en v0.1.0. PipelineForge no ejecuta workflows ni aplica cambios. Sustituye `RUTA_LOCAL` por el root del proyecto y acuerda rutas de salida fuera de ese root.

## Auditar un pipeline

> Analiza `RUTA_LOCAL` con PipelineForge. Inspecciona GitHub Actions de forma estática; no ejecutes el código ni los workflows del proyecto. Para cada hallazgo, separa hecho de inferencia y explica evidencia, ubicación, impacto, confianza, trade-offs y límites. Guarda JSON y HTML fuera del repositorio analizado.

```sh
pipelineforge analyze RUTA_LOCAL --json-out /tmp/pipelineforge-report.json --html-out /tmp/pipelineforge-dashboard.html
```

## Explorar un presupuesto

> Crea un escenario de costo con 120 ejecuciones al mes, 8.4 minutos por job, 4 jobs por ejecución, runner `ubuntu-latest` y presupuesto mensual de USD 25. Indica qué partes son estimadas, qué datos de cuenta faltan y por qué el resultado no representa una factura.

```sh
pipelineforge analyze RUTA_LOCAL --runs-per-month 120 --minutes-per-job 8.4 --jobs-per-run 4 --runner ubuntu-latest --visibility private --monthly-budget-usd 25 --json-out /tmp/pipelineforge-scenario.json
```

Los valores son supuestos de ejemplo, no métricas observadas.

## Evaluar servidores propios

> Modela costos self-hosted solo con los datos proporcionados. Pide hardware mensual, electricidad, horas de mantenimiento y tarifa laboral cuando falten; deja disponibilidad, aislamiento y exposición a incidentes como límites explícitos. No recomiendes runners persistentes para código no confiable.

```sh
pipelineforge analyze RUTA_LOCAL --monthly-hardware-usd 80 --electricity-kwh 45 --electricity-usd-per-kwh 0.18 --maintenance-hours 3 --self-hosted-hourly-rate-usd 40 --json-out /tmp/self-hosted.json
```

Parámetros de ejemplo; valida precios del operador antes de usarlos.

## Optimizar frecuencia de pruebas

> Revisa las reglas estáticas sobre eventos, filtros y concurrencia. Distingue lo que el YAML demuestra de lo que requiere historial de ejecuciones. No cambies controles de seguridad ni muevas pruebas lentas a schedule sin métricas de uso autorizadas.

```sh
pipelineforge analyze RUTA_LOCAL --json-out /tmp/test-cadence.json
```

## Comparar cloud, self-hosted e híbrido

> Compara estrategias solo con inputs disponibles. Conserva `unknown` para cuotas, tiempo de espera, almacenamiento o costo operativo faltantes. Explica controles de aislamiento y cargas no elegibles para runners propios.

```sh
pipelineforge analyze RUTA_LOCAL --runs-per-month 120 --minutes-per-job 8.4 --jobs-per-run 4 --runner ubuntu-latest --visibility private --json-out /tmp/strategies.json
```

## Preparar una propuesta de workflow

> Genera una propuesta YAML revisable para el repositorio. No la apliques. Señala placeholders, runtime y comandos que requieren confirmación del equipo, y revisa los SHA de acciones antes de uso.

```sh
pipelineforge propose RUTA_LOCAL --output /tmp/ci-proposal.yml
```

## Diseñar desde cero

> Si el repositorio no contiene señales suficientes para inferir runtime y comandos, no inventes una configuración ejecutable. Explica qué datos deben aportar los responsables y limita PipelineForge a la propuesta que puede derivar de un repositorio existente.

v0.1.0 no incluye un generador de starter project ni un comando de diseño de pipeline vacío.
