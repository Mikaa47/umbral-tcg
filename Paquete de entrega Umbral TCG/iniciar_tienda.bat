@echo off
chcp 65001 >nul
cd /d "%~dp0"
set "PYTHON="
for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python*") do if exist "%%~fD\python.exe" set "PYTHON=%%~fD\python.exe"
if not defined PYTHON (
    echo No encuentro Python 3.14. Revisa la instalacion de Python.
    pause
    exit /b 1
)
netstat -ano | findstr ":8000" | findstr "LISTENING" >nul
if errorlevel 1 (
    start "Servidor Umbral TCG" "%PYTHON%" -u "%~dp0tienda.py"
    ping -n 3 127.0.0.1 >nul
)
start "" http://localhost:8000/
