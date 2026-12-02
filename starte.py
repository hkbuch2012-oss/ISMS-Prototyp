# SPDX-FileCopyrightText: 2026 Heiko B.
# Alle Rechte vorbehalten. Siehe LICENSE.
"""Start: Webserver (waitress) auf 127.0.0.1, danach Browser öffnen."""
import os
import sys
import threading
import webbrowser

from isms import erzeuge_app

HOST = os.environ.get("ISMS_HOST", "127.0.0.1")
PORT = int(os.environ.get("ISMS_PORT", "8080"))


def main():
    app = erzeuge_app()
    adresse = f"http://{'127.0.0.1' if HOST in ('0.0.0.0', '::') else HOST}:{PORT}/"
    print("=" * 64)
    print(" ISMS-Prototyp Grundschutz++")
    print(f" Adresse im Browser: {adresse}")
    print(f" Daten: {app.config['DATENORDNER']}")
    print(" Zum Beenden dieses Fenster schließen oder Strg+C drücken.")
    print("=" * 64)
    if "--ohne-browser" not in sys.argv:
        threading.Timer(1.5, lambda: webbrowser.open(adresse)).start()
    try:
        from waitress import serve
        serve(app, host=HOST, port=PORT, threads=8)
    except ImportError:
        app.run(host=HOST, port=PORT)


if __name__ == "__main__":
    main()
