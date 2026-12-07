# Actualizar PipelineForge

Las actualizaciones son explícitas; el CLI no se actualiza solo. Obtén un wheel de un release confiable y copia su SHA-256 del registro publicado. Si pipx no cumple la versión mínima, actualízalo mediante su gestor oficial antes de continuar. La versión mínima se apoya en el [changelog oficial de pipx](https://pipx.pypa.io/stable/changelog.html), que documenta recuperación transaccional de instalaciones forzadas.

**Desde Foundation v0.1.0:** esa versión todavía no incluye el subcomando `upgrade`. Usa `install.sh` de un checkout verificado de la versión objetivo para actualizar pipx con el wheel local:

~~~sh
./install.sh --wheel /path/to/pipelineforge-0.2.0-py3-none-any.whl --sha256 TRUSTED_SHA256 --non-interactive
pipelineforge --version
pipelineforge doctor
~~~

**Desde 0.2.0.dev0 o posterior:** el subcomando `upgrade` está disponible. Primero compara el digest; luego:

~~~sh
pipelineforge upgrade --wheel /path/to/pipelineforge-0.2.0-py3-none-any.whl --sha256 TRUSTED_SHA256
pipelineforge --version
pipelineforge doctor
~~~

El subcomando exige wheel local, digest SHA-256 coincidente y metadata de distribución con nombre PipelineForge. Requiere pipx 1.19.3 o superior, cuya documentación de release registra la restauración de la instalación anterior si falla un reemplazo forzado. Delega la sustitución a pipx y no contacta un índice por cuenta propia. pipx puede resolver las dependencias declaradas del wheel mediante el índice Python configurado; los paquetes de PipelineForge no llevan telemetría.

Para cambiar la Skill sin actualizar el CLI, ejecuta pipelineforge install-skill. Solo sustituye una copia administrada que no haya sido editada. Los instaladores pueden aceptar --wheel y --sha256 al seleccionar una versión desde archivo local.

No uses un digest calculado de un archivo descargado sin verificar procedencia: el hash comprueba igualdad de bytes, no quién publicó el wheel. Esta versión no publica en PyPI ni implementa descarga automática.
