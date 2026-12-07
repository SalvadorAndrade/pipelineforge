# Compatibilidad y solución de problemas

## Compatibilidad

| Superficie | Estado | Evidencia y límite |
|---|---|---|
| Python CLI | Python 3.11+ requerido | Metadata del paquete y entry point existentes; validar instalador en cada sistema operativo de destino. |
| macOS | Validado empíricamente en macOS arm64 | pipx 1.19.3 aislado: instalación, upgrade desde v0.1.0, Doctor, reinstalación, digest incorrecto, uninstall y preservación de archivos ajenos; ver `docs/operations/sprint-003-validation.json`. No generaliza a toda versión de macOS. |
| Linux | Experimental | No hay validación empírica de distribución Linux en este entorno. |
| Windows PowerShell | Experimental | El instalador está incluido, pero no hay validación empírica de PowerShell/Windows en este entorno. |
| Codex Skill | Instalación de rutas validada; discovery pendiente | Copia en HOME aislado y en proyecto; Codex CLI 0.159.3 detectado. No se inició sesión de agente, por lo que discovery/invocación real no está comprobada. |
| Claude Code Skill | Instalación de rutas validada; discovery pendiente | Copia en HOME aislado y en proyecto; Claude Code 2.1.312 detectado. No se inició sesión de agente, por lo que discovery/invocación real no está comprobada. |
| GitHub Actions | Único proveedor de análisis nativo de Foundation | Sprint 003 no añade proveedores ni ejecuta Actions. |

Rutas Skill según la documentación consultada:

- Codex: ~/.agents/skills/ para usuario y .agents/skills/ para proyecto.
- Claude Code: ~/.claude/skills/ para usuario y .claude/skills/ para proyecto.

## Problemas comunes

**pipx no está instalado:** instálalo con la guía oficial de pipx para tu sistema. PipelineForge no invoca sudo ni instala pipx automáticamente.

**pipelineforge no está en PATH:** abre una terminal nueva y consulta pipx ensurepath. No edites perfiles de shell automáticamente.

**PyYAML no está disponible:** activa el entorno correcto o reinstala el paquete en ese entorno con pipx; para un entorno virtual de proyecto usa su propio pip.

**La Skill ya existe:** el instalador protege una Skill no registrada. Revisa el destino y decide manualmente cómo conservarla; no borres el archivo para evitar el control.

**El digest difiere:** detente y confirma que wheel y SHA-256 proceden del mismo release confiable. No intentes instalar un wheel con digest que no coincida.

**No se puede actualizar:** el update requiere un wheel local verificable. No se descarga código, no se instala desde PyPI y no se habilita actualización automática.

**Doctor muestra skill_installed pero el host no activa PipelineForge:** confirma la ruta, inicia sesión nueva y revisa el inventario/selector del host. No declares compatibilidad empírica hasta observarlo allí.

**Desinstalación conserva un archivo:** el contenido cambió tras la instalación o ya no coincide con el manifiesto. Se conserva por seguridad; revisa y quítalo manualmente si confirmas que te pertenece.

## Documentación oficial

- [Python Packaging User Guide: aplicaciones CLI con pipx](https://packaging.python.org/en/latest/guides/installing-stand-alone-command-line-tools/)
- [pipx: administrar aplicaciones](https://pipx.pypa.io/stable/how-to/manage-installed-apps.html)
- [Codex: ubicaciones de instalación de Skills](https://developers.openai.com/api/reference/cli)
- [Claude Code: Skills y ubicaciones](https://code.claude.com/docs/en/skills)
