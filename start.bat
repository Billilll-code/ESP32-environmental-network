@echo off
rem Starts the whole laptop side with one double-click:
rem   1. Mosquitto broker   2. ingest.py (stores readings)   3. Streamlit dashboard
rem Each runs in its own window; close a window (or run stop.bat) to stop it.
rem Run "start.bat demo" (or start-demo.bat) to also start the simulated nodes.

setlocal
cd /d "%~dp0"

rem ---- Find Python: a .venv in the repository first, then the py launcher ----
set "PY="
if exist ".venv\Scripts\python.exe" set "PY=%CD%\.venv\Scripts\python.exe"
if not defined PY where py >nul 2>nul && set "PY=py -3"
if not defined PY where python >nul 2>nul && set "PY=python"
if not defined PY (
    echo Python was not found. Install Python 3.11 or newer from python.org.
    pause
    exit /b 1
)

rem ---- Install the Python packages the first time ----
%PY% -c "import paho.mqtt, streamlit" >nul 2>nul
if errorlevel 1 (
    echo Installing Python packages, this happens once...
    %PY% -m pip install -r coordinator\requirements.txt -r dashboard\requirements.txt
    if errorlevel 1 (
        echo Package install failed.
        pause
        exit /b 1
    )
)

rem ---- 1. Broker: skip if something already listens on port 1883 ----
netstat -an | findstr /r /c:":1883 .*LISTENING" >nul
if errorlevel 1 (
    if not exist "%ProgramFiles%\mosquitto\mosquitto.exe" (
        echo Mosquitto not found in "%ProgramFiles%\mosquitto". See coordinator\README.md.
        pause
        exit /b 1
    )
    start "envnet broker" /d coordinator "%ProgramFiles%\mosquitto\mosquitto.exe" -c mosquitto.conf -v
    timeout /t 2 /nobreak >nul
) else (
    echo A broker is already running on port 1883, using it.
    echo If nodes cannot connect, it may be the Mosquitto Windows service in
    echo localhost-only mode: see coordinator\README.md.
)

rem ---- 2. Ingest service ----
start "envnet ingest" /d coordinator %PY% ingest.py
timeout /t 2 /nobreak >nul

rem ---- Optional: simulated nodes ----
if /i "%~1"=="demo" start "envnet fake nodes" /d coordinator %PY% fake_nodes.py

rem ---- 3. Dashboard (opens the browser at http://localhost:8501) ----
start "envnet dashboard" %PY% -m streamlit run dashboard\app.py

echo Started. The dashboard opens in your browser at http://localhost:8501
timeout /t 5 >nul
