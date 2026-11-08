#!/usr/bin/env bash
# macOS launcher for the local UNICC Testing Agent interface.
set -euo pipefail

cd "$(dirname "$0")"

if [[ ! -x ".venv/bin/python" ]]; then
  echo "Setup has not been completed. Open setup.command first."
  exit 1
fi

if ! ".venv/bin/python" -c 'import streamlit' >/dev/null 2>&1; then
  echo "Streamlit is not installed in this project's virtual environment."
  echo "Open setup.command, let it finish, and then try again."
  exit 1
fi

echo "Starting the local UNICC Testing Agent interface..."
echo "Leave this Terminal window open while you use the app. Press Control-C here when finished."
exec ".venv/bin/python" -m streamlit run app/streamlit_app.py --server.headless=false
