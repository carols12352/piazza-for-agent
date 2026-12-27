#!/bin/bash
set -eu
cd "$(dirname "$0")"
PYTHON=""
for candidate in /opt/homebrew/bin/python3.13 /opt/homebrew/bin/python3.12 /opt/homebrew/bin/python3.11 /usr/local/bin/python3.13 /usr/local/bin/python3.12 /usr/local/bin/python3.11 python3.13 python3.12 python3.11 python3; do
  if command -v "$candidate" >/dev/null 2>&1 && "$candidate" -c 'import sys; sys.exit(sys.version_info < (3,11))'; then PYTHON="$(command -v "$candidate")"; break; fi
done
if [ -z "$PYTHON" ]; then printf '%s\n' 'Python 3.11 or newer is required. Install it from python.org or Homebrew, then run this installer again.'; exit 1; fi
"$PYTHON" -m venv "$HOME/.local/share/piazza-agent/venv"
"$HOME/.local/share/piazza-agent/venv/bin/python" -m pip install .
mkdir -p "$HOME/.local/bin"
ln -sf "$HOME/.local/share/piazza-agent/venv/bin/piazza-agent" "$HOME/.local/bin/piazza-agent"
printf '\nInstalled. Choose a local agent to configure.\n1) Codex  2) Claude Code  3) Skip\n'
read -r choice
case "$choice" in
  1) "$HOME/.local/bin/piazza-agent" setup codex ;;
  2) "$HOME/.local/bin/piazza-agent" setup claude ;;
esac
printf '\nOpening Piazza login.\n'
"$HOME/.local/bin/piazza-agent" login
