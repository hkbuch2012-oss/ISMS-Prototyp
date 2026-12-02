@echo off
REM SPDX-FileCopyrightText: 2026 Heiko B.
REM Alle Rechte vorbehalten. Siehe LICENSE.
chcp 65001 >nul
title ISMS-Prototyp Grundschutz++
cd /d "%~dp0"

if exist ".venv\Scripts\python.exe" goto starten

echo Erster Start: Die Programmumgebung wird eingerichtet. Das dauert etwa eine Minute.
set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY where python >nul 2>nul && set "PY=python"
if not defined PY goto keinpython
%PY% -m venv .venv
if errorlevel 1 goto keinpython
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -q -r requirements.txt
if errorlevel 1 goto pipfehler

:starten
".venv\Scripts\python.exe" starte.py
pause
exit /b 0

:keinpython
echo.
echo Python wurde nicht gefunden. Bitte Python 3.10 oder neuer von https://www.python.org installieren
echo und dabei "Add python.exe to PATH" ankreuzen. Danach diese Datei erneut starten.
pause
exit /b 1

:pipfehler
echo.
echo Die benoetigten Pakete konnten nicht installiert werden. Haeufige Ursache ist ein Proxy oder
echo fehlender Internetzugang. Hinweise dazu stehen in der ANLEITUNG.md im Abschnitt Fehlerbehebung.
rmdir /s /q .venv
pause
exit /b 1
