# Instalación

## Requisitos

- Python 3.11 o superior.
- pipx para instalar el CLI aislado a nivel de usuario; 1.19.3+ si se instala/reemplaza desde un wheel y se requiere rollback transaccional.
- Un checkout local o un wheel local de PipelineForge.
- Codex y/o Claude Code solo si se quiere instalar la Skill.

No se requieren permisos de administrador, credenciales, runners ni servicios permanentes. Los instaladores no descargan ni ejecutan scripts remotos. La instalación del paquete puede necesitar descargar PyYAML desde el índice Python configurado si no está disponible localmente.

## Checkout local

macOS/Linux:

~~~sh
./install.sh
pipelineforge --version
pipelineforge doctor
~~~

Windows PowerShell:

~~~powershell
.\install.ps1
pipelineforge --version
pipelineforge doctor
~~~

Opciones comunes para ambos instaladores:

~~~text
--cli-only
--skill-only
--scope user|project
--agent codex|claude|both
--wheel FILE --sha256 DIGEST
--non-interactive
~~~

La instalación predeterminada usa pipx para el CLI y copia una única Skill canónica a las ubicaciones personales de ambos hosts. --scope project coloca la Skill en el directorio actual del proyecto; el CLI sigue siendo de usuario mediante pipx. --skill-only requiere que pipelineforge ya esté disponible en PATH. La repetición es idempotente cuando los archivos administrados no han cambiado; los conflictos se rechazan.

Elija la versión con un checkout fijado a un commit/tag verificado o con un wheel local cuyo digest venga de un registro de release confiable. Los scripts comprueban SHA-256 y el nombre de distribución antes de ejecutar pipx. No se descarga el instalador desde la red.

## CLI dentro de un entorno de proyecto

Para aislar el CLI dentro de un entorno virtual existente:

~~~sh
python -m venv .venv
. .venv/bin/activate
python -m pip install /path/to/pipelineforge-checkout
pipelineforge doctor
~~~

PowerShell:

~~~powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install C:\path\to\pipelineforge-checkout
pipelineforge doctor
~~~

El usuario administra y actualiza ese entorno virtual con pip; pipelineforge uninstall no lo borra. Para quitar solo la Skill de un proyecto, use pipelineforge uninstall --component skills --scope project --root PATH.

## Verificación

pipelineforge --version muestra la versión instalada. pipelineforge doctor revisa Python, metadata del paquete, PATH, PyYAML, ubicación, hosts disponibles, rutas de Skills, permisos e integridad de las Skills registradas. Use --json para automatización. El chequeo de updates no se ejecuta por defecto.

Vea también [Skills de agentes](agent-skills.md), [Doctor](doctor.md), [actualizar](upgrade.md), [desinstalar](uninstall.md) y [compatibilidad y solución de problemas](compatibility.md).
