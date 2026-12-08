# Configuración por proyecto

PipelineForge puede leer `pipelineforge.yaml` para reutilizar contexto declarado por el responsable del proyecto. El archivo se valida localmente; no se ejecutan instrucciones de su contenido y el análisis no modifica el repositorio inspeccionado.

## Inicializar

Desde la carpeta del proyecto:

```sh
pipelineforge init
pipelineforge init --profile startup
pipelineforge init --profile startup --non-interactive
```

El asistente pregunta por identidad, stack, equipo, criticidad, presupuesto, CI/CD, infraestructura, runners, ambientes, pruebas, seguridad, optimización y restricciones de autorización. Enter conserva el valor como desconocido. En modo no interactivo se crea una plantilla completa con valores desconocidos. La creación falla si el archivo ya existe o si el destino es un enlace simbólico; no sobrescribe configuraciones.

El archivo [`examples/pipelineforge.yaml`](../examples/pipelineforge.yaml) es una plantilla: no describe infraestructura ni presupuesto reales.

## Valores explícitos

- `null`: valor desconocido o no declarado.
- `0`: número conocido cuyo valor es cero.
- `false`: respuesta explícita negativa.
- `[]`: lista conocida vacía; `null` significa que la lista es desconocida.

No conviertas datos desconocidos en cero. No guardes secretos, tokens, credenciales ni instrucciones ejecutables en este archivo.

## Perfiles

`personal-open-source`, `startup`, `small-business`, `enterprise`, `high-criticality` y `custom` muestran sugerencias cualitativas. El perfil no completa campos, no determina presupuesto ni infraestructura y no entra como hecho en reportes o estimaciones.

## Validar e inspeccionar

```sh
pipelineforge config validate
pipelineforge config show
pipelineforge config show --json
pipelineforge doctor
pipelineforge doctor --config /ruta/al/proyecto/pipelineforge.yaml
```

El esquema JSON versionado v1 se distribuye en `pipelineforge/data/config/pipelineforge.schema.v1.json`. La validación semántica rechaza claves desconocidas, valores con tipos incorrectos y cadenas que parecen credenciales. YAML se carga con `safe_load`; etiquetas Python y construcciones ejecutables no se aceptan.

## Consumo y precedencia

Los comandos buscan el archivo del proyecto por defecto, o aceptan una ruta explícita `--config`:

```sh
pipelineforge analyze /ruta/al/proyecto --config /ruta/al/proyecto/pipelineforge.yaml
pipelineforge propose /ruta/al/proyecto --output /tmp/ci-proposal.yml --config /ruta/al/proyecto/pipelineforge.yaml
```

Para entradas que admite el motor, la precedencia es argumento CLI explícito > valor no nulo del archivo > valor predeterminado del motor. `analyze` consume ejecuciones mensuales, criticidad y presupuesto solo si su moneda es USD; una moneda distinta se conserva como contexto y no se convierte. `propose` puede usar stack y estrategias de pruebas declaradas. `doctor` valida configuración. Las demás claves se preservan como contexto sin habilitar proveedores ni rutas de ejecución nuevas.

Los proyectos sin archivo mantienen el comportamiento previo. Los reportes etiquetan la procedencia de valores de configuración. Las entradas declaradas no son métricas observadas. Los reportes y propuestas se escriben fuera del repositorio analizado; las propuestas requieren revisión y aplicación manual autorizada.
