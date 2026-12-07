# Skills para Codex y Claude Code

PipelineForge conserva una sola fuente canónica en skills/pipelineforge/SKILL.md. El paquete instala esa misma Skill como archivo de datos para que el instalador la encuentre desde un wheel.

| Host | Usuario | Proyecto |
|---|---|---|
| Codex | ~/.agents/skills/pipelineforge/ | .agents/skills/pipelineforge/ |
| Claude Code | ~/.claude/skills/pipelineforge/ | .claude/skills/pipelineforge/ |

Estas rutas se basan en documentación oficial de los hosts. La instalación de una Skill no prueba que una sesión activa la haya descubierto ni invocado; iniciar una sesión nueva puede ser necesario.

~~~sh
pipelineforge install-skill --scope user --agent both
pipelineforge install-skill --scope project --root /path/to/project --agent codex
~~~

El instalador crea un manifiesto con las rutas y SHA-256 que administra. Si una Skill existente no figura en ese manifiesto o su contenido ya cambió, no la reemplaza. Para actualizar, vuelve a ejecutar install-skill; solo se reemplaza una copia propia cuyo digest todavía coincide con el registro. Para quitar:

~~~sh
pipelineforge uninstall --component skills --scope user --agent both
pipelineforge uninstall --component skills --scope project --root /path/to/project --agent codex
~~~

La Skill llama a la CLI instalada; no duplica reglas ni análisis. El análisis sigue siendo local y de solo lectura. Ninguna modificación del pipeline analizado queda autorizada por instalar la Skill.

## Validación y límites

Codex y Claude Code fueron documentados mediante las ubicaciones oficiales. No se afirma validación de descubrimiento real salvo que se haya abierto el host, iniciado una sesión nueva y observado la Skill en su inventario. La disponibilidad de un ejecutable host en PATH tampoco lo prueba.
