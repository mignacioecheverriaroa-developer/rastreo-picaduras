@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Rastreo de Picaduras

set "PY="
py -3.12 --version >nul 2>nul && set "PY=py -3.12"
if not defined PY py -3 --version >nul 2>nul && set "PY=py -3"
if not defined PY python --version >nul 2>nul && set "PY=python"
if not defined PY goto sinpython

if exist ".venv\Scripts\python.exe" goto iniciar
echo Preparando la app por primera vez. Puede tardar unos minutos...
%PY% -m venv .venv
if errorlevel 1 goto error
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto error

:iniciar
echo.
echo La app se abrira en el navegador: http://localhost:8000
echo Para cerrarla, cierra esta ventana.
echo.
start "" cmd /c "timeout /t 5 >nul & start http://localhost:8000"
".venv\Scripts\python.exe" -m uvicorn app.main:create_app --factory --host 127.0.0.1 --port 8000
pause
exit /b 0

:sinpython
echo No encontre Python en este computador.
echo Instala Python 3.12 desde https://www.python.org/downloads/ marcando la casilla "Add python.exe to PATH",
echo o abre PowerShell y escribe:  winget install Python.Python.3.12
echo Luego vuelve a hacer doble clic en INICIAR.bat
pause
exit /b 1

:error
echo.
echo Hubo un error. Copia el texto de arriba y enviaselo a Claude.
pause
exit /b 1
