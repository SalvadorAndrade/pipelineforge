# Desinstalar PipelineForge

Para quitar la instalación de usuario completa:

~~~sh
./uninstall.sh
~~~

En PowerShell:

~~~powershell
.\uninstall.ps1
~~~

Los scripts consultan el registro de propiedad antes de retirar la Skill y usan pipx para quitar su CLI. Si se cambió un archivo administrado, se conserva y se informa del conflicto. Las configuraciones y Skills ajenas no se eliminan.

Para quitar solo Skills:

~~~sh
pipelineforge uninstall --component skills --scope user --agent both
pipelineforge uninstall --component skills --scope project --root /path/to/project --agent codex
~~~

Para el CLI instalado en un entorno virtual de proyecto, elimina ese entorno mediante su gestor después de verificar su ruta. El comando de desinstalación de PipelineForge nunca borra un entorno virtual arbitrario.
