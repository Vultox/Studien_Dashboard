@echo off
cd /d "%~dp0"
chcp 65001 >nul
title Studien-Dashboard

echo === Studien-Dashboard wird vorbereitet ===

set "PY_CMD=python"
python --version >nul 2>&1
if errorlevel 1 set "PY_CMD=py -3"

%PY_CMD% --version >nul 2>&1
if errorlevel 1 goto kein_python

if exist ".venv\Scripts\python.exe" goto install_deps
echo Erstelle virtuelle Umgebung (.venv)...
%PY_CMD% -m venv .venv
if errorlevel 1 goto fehler

:install_deps
echo Installiere Abhaengigkeiten...
.venv\Scripts\python.exe -m pip install --quiet -r requirements.txt
if errorlevel 1 goto fehler

.venv\Scripts\python.exe main.py
echo.
pause
exit /b 0

:kein_python
echo.
echo [FEHLER] Python wurde nicht gefunden. Bitte Python 3.10 oder neuer installieren.
pause
exit /b 1

:fehler
echo.
echo [FEHLER] Beim Starten ist ein Fehler aufgetreten.
pause
exit /b 1