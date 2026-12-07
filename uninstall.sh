#!/bin/sh
set -eu
scope=user
agent=both
while [ "$#" -gt 0 ]; do
  case "$1" in
    --scope) [ "$#" -ge 2 ] || { echo "missing --scope value" >&2; exit 2; }; scope=$2; shift 2 ;;
    --agent) [ "$#" -ge 2 ] || { echo "missing --agent value" >&2; exit 2; }; agent=$2; shift 2 ;;
    --help|-h) echo "Usage: ./uninstall.sh [--scope user|project] [--agent codex|claude|both]"; exit 0 ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
done
case "$scope" in user|project) ;; *) echo "scope must be user or project" >&2; exit 2 ;; esac
case "$agent" in codex|claude|both) ;; *) echo "agent must be codex, claude, or both" >&2; exit 2 ;; esac
command -v pipelineforge >/dev/null 2>&1 || { echo "pipelineforge CLI is required to safely inspect its ownership manifest" >&2; exit 2; }
set -- uninstall --component skills --scope "$scope" --agent "$agent"
if [ "$scope" = project ]; then set -- "$@" --root "$(pwd -P)"; fi
pipelineforge "$@"
if [ "$scope" = user ]; then
  pipelineforge uninstall --component cli
fi
