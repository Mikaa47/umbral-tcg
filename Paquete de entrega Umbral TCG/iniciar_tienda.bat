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
rem Reinicia únicamente el servidor Python lanzado desde esta carpeta.
powershell -NoProfile -Command "$app = [System.IO.Path]::GetFullPath('%~dp0tienda.py'); $listeners = Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue; foreach ($listener in $listeners) { $proc = Get-CimInstance Win32_Process -Filter ('ProcessId = ' + $listener.OwningProcess) -ErrorAction SilentlyContinue; if ($proc -and $proc.CommandLine -like ('*' + $app + '*')) { Stop-Process -Id $proc.ProcessId -Force -ErrorAction SilentlyContinue } }"
netstat -ano | findstr ":8000" | findstr "LISTENING" >nul
if not errorlevel 1 (
    echo El puerto 8000 esta ocupado por otra aplicacion. No la he cerrado.
    echo Cierra esa aplicacion o elige otro puerto antes de iniciar Umbral.
    pause
    exit /b 1
)
start "Servidor Umbral TCG" "%PYTHON%" -u "%~dp0tienda.py"
ping -n 3 127.0.0.1 >nul
start "" http://localhost:8000/
