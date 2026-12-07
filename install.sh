#!/bin/sh
set -eu

usage() {
  cat <<'EOF'
Usage: ./install.sh [--scope user|project] [--agent codex|claude|both]
                    [--cli-only|--skill-only] [--wheel FILE --sha256 HEX]
                    [--non-interactive]

Installs the checked-out PipelineForge package with pipx and/or its canonical
Agent Skill. Project scope writes only to the current directory's agent skill
folder. No administrator privileges are requested.
EOF
}

scope=user
agent=both
mode=all
wheel=
digest=
while [ "$#" -gt 0 ]; do
  case "$1" in
    --scope) [ "$#" -ge 2 ] || { echo "missing --scope value" >&2; exit 2; }; scope=$2; shift 2 ;;
    --agent) [ "$#" -ge 2 ] || { echo "missing --agent value" >&2; exit 2; }; agent=$2; shift 2 ;;
    --cli-only) mode=cli; shift ;;
    --skill-only) mode=skill; shift ;;
    --wheel) [ "$#" -ge 2 ] || { echo "missing --wheel value" >&2; exit 2; }; wheel=$2; shift 2 ;;
    --sha256) [ "$#" -ge 2 ] || { echo "missing --sha256 value" >&2; exit 2; }; digest=$2; shift 2 ;;
    --non-interactive) shift ;;
    --help|-h) usage; exit 0 ;;
    *) printf 'pipelineforge installer: unknown option: %s\n' "$1" >&2; usage >&2; exit 2 ;;
  esac
done
case "$scope" in user|project) ;; *) echo "scope must be user or project" >&2; exit 2 ;; esac
case "$agent" in codex|claude|both) ;; *) echo "agent must be codex, claude, or both" >&2; exit 2 ;; esac
if [ "$mode" != skill ] && ! command -v pipx >/dev/null 2>&1; then
  echo "pipx is required for CLI installation; install it using the official pipx guide and retry." >&2
  exit 2
fi
if [ -n "$wheel" ]; then
  if [ -z "$digest" ]; then echo "--wheel requires --sha256" >&2; exit 2; fi
  [ ! -L "$wheel" ] || { echo "refusing a symlink wheel path" >&2; exit 2; }
  if command -v shasum >/dev/null 2>&1; then actual=$(shasum -a 256 "$wheel" | awk '{print $1}')
  elif command -v sha256sum >/dev/null 2>&1; then actual=$(sha256sum "$wheel" | awk '{print $1}')
  else echo "shasum or sha256sum is required to verify a wheel" >&2; exit 2
  fi
  [ "$actual" = "$(printf '%s' "$digest" | tr '[:upper:]' '[:lower:]')" ] || { echo "wheel SHA-256 mismatch; nothing installed" >&2; exit 2; }
  python3 -c 'import sys,zipfile; z=zipfile.ZipFile(sys.argv[1]); n=[p for p in z.namelist() if p.endswith(".dist-info/METADATA")]; assert len(n)==1, "invalid wheel metadata"; m=z.read(n[0]).decode("utf-8","replace"); assert any(x.lower()=="name: pipelineforge" for x in m.splitlines()), "wheel is not PipelineForge"' "$wheel"
  pipx_version=$(pipx --version)
  python3 -c 'import re,sys; m=re.search(r"([0-9]+)\.([0-9]+)\.([0-9]+)",sys.argv[1]); assert m and tuple(map(int,m.groups())) >= (1,19,3), "wheel replacement requires pipx 1.19.3 or newer for transactional rollback"' "$pipx_version"
fi

root=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
target="$root"
if [ "$scope" = project ]; then target=$(pwd -P); fi
had_cli=0
if command -v pipelineforge >/dev/null 2>&1; then had_cli=1; fi
installed_by_this_run=0
cleanup() {
  status=$?
  trap - EXIT HUP INT TERM
  if [ "$status" -ne 0 ] && [ "$installed_by_this_run" -eq 1 ] && [ "$had_cli" -eq 0 ]; then
    pipx uninstall pipelineforge >/dev/null 2>&1 || true
  fi
  exit "$status"
}
trap cleanup EXIT HUP INT TERM

if [ "$mode" != skill ]; then
  if [ -n "$wheel" ]; then
    pipx install --force "$wheel"
  elif ! pipx list --short 2>/dev/null | awk '$1 == "pipelineforge" {found=1} END {exit !found}'; then
    pipx install "$root"
    installed_by_this_run=1
  fi
fi
if [ "$mode" != cli ]; then
  if ! command -v pipelineforge >/dev/null 2>&1; then
    echo "PipelineForge CLI is not available on PATH; reopen the terminal or run pipx ensurepath." >&2
    exit 2
  fi
  if [ "$scope" = project ]; then
    pipelineforge install-skill --scope project --root "$target" --agent "$agent"
  else
    pipelineforge install-skill --scope user --agent "$agent"
  fi
fi
trap - EXIT HUP INT TERM
echo "PipelineForge installation complete. Run: pipelineforge doctor"
