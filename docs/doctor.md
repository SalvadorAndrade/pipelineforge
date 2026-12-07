# Diagnóstico local

Ejecuta:

~~~sh
pipelineforge doctor
pipelineforge doctor --json
pipelineforge doctor --check-updates
~~~

El chequeo por defecto es local: versión de Python y PipelineForge, presencia de PATH, importación de PyYAML, ubicación del paquete, pipx, ejecutables host, rutas de Skills, escritura posible en directorios existentes e integridad de las Skills anotadas en los manifiestos del usuario y proyecto actual.

--json produce el mismo conjunto de resultados en JSON para automatización. Los estados host_detected o skill_installed son observaciones de CLI/sistema de archivos; no verifican el discovery ni la activación del agente. Si la ruta personal no existe, la comprobación de permisos reporta needs_attention sin crear directorios.

--check-updates es opt-in y realiza una solicitud GET anónima a GitHub Releases. No lee tokens de gh ni envía datos del proyecto. Solo informa una versión publicada; no instala nada. Un error de red aparece como unavailable y no cambia el diagnóstico local. La comparación reconoce versiones estables X.Y.Z; versiones prerelease se reportan como desconocidas.
