@echo off
rem Stops what start.bat started, by closing its windows.
rem The simulated nodes stop first, so the broker can still mark them offline.
taskkill /fi "WINDOWTITLE eq envnet fake nodes*" /t /f >nul 2>nul
timeout /t 2 /nobreak >nul
taskkill /fi "WINDOWTITLE eq envnet dashboard*" /t /f >nul 2>nul
taskkill /fi "WINDOWTITLE eq envnet ingest*" /t /f >nul 2>nul
taskkill /fi "WINDOWTITLE eq envnet broker*" /t /f >nul 2>nul
echo Stopped.
timeout /t 2 >nul
