#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
SKILL_DIR="$(cd -- "$SCRIPT_DIR/.." && pwd)"
VENV_DIR="$SKILL_DIR/.venv"

usage() {
  cat <<'EOF'
Usage:
  bash scripts/setup_env.sh --check
  bash scripts/setup_env.sh --create-venv [path]
  bash scripts/setup_env.sh --install pillow [venv-path]
  bash scripts/setup_env.sh --install segmentation [venv-path]

The base tools use Python's standard library. Optional packages are installed only
when explicitly requested. Segmentation may download model weights on first use;
GPU runtimes, Blender, Node, and media models are never installed by this script.
EOF
}

check() {
  python_cmd="${PYTHON:-python3}"
  if ! command -v "$python_cmd" >/dev/null 2>&1; then
    echo "Python 3.10+ was not found (looked for $python_cmd)." >&2
    return 2
  fi
  "$python_cmd" - <<'PY'
import sys
print(f"Python {sys.version.split()[0]} {'OK' if sys.version_info >= (3, 10) else 'too old; need 3.10+'}")
raise SystemExit(0 if sys.version_info >= (3, 10) else 2)
PY
  for tool in ffmpeg ffprobe blender node; do
    if command -v "$tool" >/dev/null 2>&1; then
      echo "$tool: $(command -v "$tool")"
    else
      echo "$tool: not found (optional)"
    fi
  done
  "$python_cmd" "$SCRIPT_DIR/mg.py" capabilities
}

case "${1:-}" in
  --check)
    check
    ;;
  --create-venv)
    if [[ -n "${2:-}" ]]; then VENV_DIR="$2"; fi
    python_cmd="${PYTHON:-python3}"
    "$python_cmd" -m venv "$VENV_DIR"
    echo "Created isolated environment: $VENV_DIR"
    echo "Activate it manually, then request an optional package with --install."
    ;;
  --install)
    package="${2:-}"
    if [[ -n "${3:-}" ]]; then VENV_DIR="$3"; fi
    if [[ ! -x "$VENV_DIR/bin/python" ]]; then
      echo "No venv Python found at $VENV_DIR. Create one explicitly with --create-venv." >&2
      exit 2
    fi
    case "$package" in
      pillow) "$VENV_DIR/bin/python" -m pip install Pillow ;;
      segmentation) "$VENV_DIR/bin/python" -m pip install 'rembg[cpu]' Pillow ;;
      *) usage; echo "Unknown optional package group: $package" >&2; exit 2 ;;
    esac
    ;;
  *)
    usage
    exit 2
    ;;
esac
