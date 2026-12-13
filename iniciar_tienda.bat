@echo off
chcp 65001 >nul
cd /d "%~dp0"
set "PYTHON="
for /d %%D in ("%USERPROFILE%\AppData\Local\Programs\Python\Python*") do if exist "%%~fD\python.exe" set "PYTHON=%%~fD\python.exe"
if not defined PYTHON if exist "C:\Users\ppvaz\AppData\Local\Programs\Python\Python314\python.exe" set "PYTHON=C:\Users\ppvaz\AppData\Local\Programs\Python\Python314\python.exe"
for /d %%D in ("%ProgramFiles%\Python*") do if not defined PYTHON if exist "%%~fD\python.exe" set "PYTHON=%%~fD\python.exe"
if not defined PYTHON (
    for /f "delims=" %%P in ('where py 2^>nul') do if not defined PYTHON set "PYTHON=%%P"
    if defined PYTHON set "PYTHON_ARGS=-3"
)
if not defined PYTHON (
    echo No encuentro Python ni el lanzador py. Instala Python 3.12 o posterior.
    pause
    exit /b 1
)
netstat -ano | findstr ":8000" | findstr "LISTENING" >nul
if not errorlevel 1 (
    echo La tienda ya esta abierta. Si acabas de actualizar archivos, cierra su ventana de servidor y vuelve a iniciar este acceso directo.
) else (
    start "Servidor Umbral TCG" "%PYTHON%" %PYTHON_ARGS% -u "%~dp0tienda.py"
    ping -n 3 127.0.0.1 >nul
)
start "" http://localhost:8000/
