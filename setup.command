#!/usr/bin/env bash
# macOS setup for the local UNICC Testing Agent interface.
set -euo pipefail

cd "$(dirname "$0")"

venv=".venv"
python_cmd=""

is_compatible_python() {
  "$1" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)' >/dev/null 2>&1
}

# Preserve a working project environment; do not delete or replace it.
if [[ -x "$venv/bin/python" ]]; then
  if is_compatible_python "$venv/bin/python"; then
    python_cmd="$venv/bin/python"
    echo "Using the existing project virtual environment."
  fi
fi

if [[ -z "$python_cmd" && -e "$venv" ]]; then
  echo
  echo "The existing .venv is not usable with Python 3.10 or newer."
  echo "It was left unchanged to protect your local setup and research files."
  echo "Ask the project owner for help, or rename .venv and run this script again."
  exit 1
fi

if [[ -z "$python_cmd" ]]; then
  if ! command -v python3 >/dev/null 2>&1 || ! is_compatible_python python3; then
    echo
    echo "Python 3.10 or newer was not found."
    echo "Install it from the official Python website: https://www.python.org/downloads/macos/"
    echo "Then close Terminal, open setup.command again, and try again."
    exit 1
  fi

  echo "Creating a project-local virtual environment..."
  python3 -m venv "$venv"
  python_cmd="$venv/bin/python"
fi

echo "Installing the project's required Python packages..."
"$python_cmd" -m pip install --upgrade pip
"$python_cmd" -m pip install -r requirements.txt

echo
echo "Setup complete. Open start.command to launch the local interface."
