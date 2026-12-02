#!/bin/sh
# SPDX-FileCopyrightText: 2026 Heiko B.
# Alle Rechte vorbehalten. Siehe LICENSE.
# Start unter Linux oder macOS
cd "$(dirname "$0")"
if [ ! -x .venv/bin/python ]; then
  echo "Erster Start: Programmumgebung wird eingerichtet ..."
  python3 -m venv .venv && .venv/bin/pip install -q -r requirements.txt || exit 1
fi
exec .venv/bin/python starte.py "$@"
