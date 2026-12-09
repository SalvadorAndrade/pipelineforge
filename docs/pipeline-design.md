# Discovery y diseño CI/CD

`pipelineforge discover` inventaría marcadores de stack, gestores, workspaces, componentes, rutas de migración, linters, contenedores, workflows y scripts declarados. Cada hallazgo conserva el path de evidencia y su confianza. Los scripts solo se enumeran: nunca se ejecutan. Las detecciones no prueban que una herramienta funcione o que una configuración esté completa.

`pipelineforge design` agrega un grafo de eventos y jobs, estrategia de pruebas proporcional a las señales y configuración, comparación cloud/propia/híbrida, ambientes declarados, costos conocidos o desconocidos y propuestas JSON, YAML conceptual y HTML offline. Ejemplo:

```sh
pipelineforge discover ./project --json-out /tmp/discovery.json
pipelineforge design ./project --config ./pipelineforge.yaml --strategy balanced \
  --json-out /tmp/design.json --html-out /tmp/design.html
```

Puede usarse sin configuración. `--strategy` acepta `economy`, `balanced` o `high-assurance`; sin opción, presenta las tres cuando se pueden comparar. Se pueden pasar volumen, minutos, jobs, runner y presupuesto para estimar costos. Los datos ausentes no equivalen a cero. Solo se presupuestan escenarios basados en las entradas provistas y en el snapshot fechado ya incluido.

Los eventos cubiertos son pull request, push, integración a main, staging, producción, release y programado. El grafo es una recomendación: no se inventan comandos de build/test/deploy ni se crean despliegues ejecutables sin destinos y contratos verificados. YAML con placeholders es conceptual, aunque su sintaxis sea parseable. No se ejecutan workflows ni código externo.

## Límites y seguridad

El escaneo es local, acotado y no sigue symlinks. Trata archivos del proyecto como datos. No copia el contenido completo de manifests a los reportes. El usuario debe revisar los hallazgos y confirmar runtime, comandos, permisos, cuotas y destinos. La propia infraestructura requiere aislamiento, capacidad y costos de operación explícitos; nunca se recomienda para runners de código no confiable sin aislamiento.
