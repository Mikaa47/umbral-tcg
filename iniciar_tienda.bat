@echo off
chcp 65001 >nul
cd /d "%~dp0"
set "UMBRAL_ROOT=%~dp0"

set "PYTHON="
for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python*") do if exist "%%~fD\python.exe" set "PYTHON=%%~fD\python.exe"
if not defined PYTHON if exist "C:\Users\ppvaz\AppData\Local\Programs\Python\Python314\python.exe" set "PYTHON=C:\Users\ppvaz\AppData\Local\Programs\Python\Python314\python.exe"
if not defined PYTHON (
    for /f "delims=" %%P in ('where py 2^>nul') do if not defined PYTHON set "PYTHON=%%P"
    if defined PYTHON set "PYTHON_ARGS=-3"
)
if not defined PYTHON (
    echo No encuentro Python. Instala Python 3.12 o posterior y vuelve a intentarlo.
    pause
    exit /b 1
)

set "PUERTO=8000"
:buscar_puerto
powershell -NoProfile -Command "try { $hash = [BitConverter]::ToString([Security.Cryptography.SHA256]::Create().ComputeHash([IO.File]::ReadAllBytes($env:UMBRAL_ROOT + 'tienda.py'))).Replace('-',''); $r = Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:%PUERTO%/' -TimeoutSec 5; if ($r.Headers['X-Umbral-Source'] -eq $hash) { exit 0 } } catch {}; exit 1" >nul 2>nul
if not errorlevel 1 goto abrir_chrome
netstat -ano | findstr /R /C:":%PUERTO% .*LISTENING" >nul
if errorlevel 1 goto puerto_libre
set /a PUERTO+=1
if %PUERTO% GTR 8010 (
    echo No encuentro un puerto libre entre 8000 y 8010. Cierra una ventana antigua de Umbral TCG y vuelve a abrir este archivo.
    pause
    exit /b 1
)
goto buscar_puerto
:puerto_libre

set "UMBRAL_PORT=%PUERTO%"
for %%P in ("%PYTHON%") do set "PYTHONW=%%~dpPpythonw.exe"
if exist "%PYTHONW%" (
    start "" "%PYTHONW%" "%~dp0tienda.py"
) else (
    start "Servidor Umbral TCG" "%PYTHON%" %PYTHON_ARGS% -u "%~dp0tienda.py"
)

set "INTENTOS=0"
:esperar_servidor
set /a INTENTOS+=1
powershell -NoProfile -Command "try { $r = Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:%PUERTO%/' -TimeoutSec 5; if ($r.StatusCode -eq 200) { exit 0 } else { exit 1 } } catch { exit 1 }" >nul 2>nul
if not errorlevel 1 goto abrir_chrome
if %INTENTOS% GEQ 10 (
    echo No se pudo iniciar Umbral TCG. Comprueba que Python esta instalado.
    pause
    exit /b 1
)
ping -n 2 127.0.0.1 >nul
goto esperar_servidor

:abrir_chrome
set "CHROME=%ProgramFiles%\Google\Chrome\Application\chrome.exe"
if not exist "%CHROME%" set "CHROME=%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"
if not exist "%CHROME%" set "CHROME=%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"
if exist "%CHROME%" (
    start "" "%CHROME%" "http://127.0.0.1:%PUERTO%/"
) else (
    start "" "http://127.0.0.1:%PUERTO%/"
)
exit /b 0

