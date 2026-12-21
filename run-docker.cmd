@echo off
setlocal
cd /d "%~dp0"
set "AIRFRAME_DOCKER=docker"
if exist "%ProgramFiles%\Docker\Docker\resources\bin\docker.exe" set "AIRFRAME_DOCKER=%ProgramFiles%\Docker\Docker\resources\bin\docker.exe"
echo Building and starting Airframe locally...
"%AIRFRAME_DOCKER%" compose -p airframe up --build -d
if errorlevel 1 (
  echo.
  echo Airframe could not start. Check the error above and ensure Docker Desktop is running.
  pause
  exit /b 1
)
echo.
"%AIRFRAME_DOCKER%" compose -p airframe ps
echo.
echo Open http://localhost:8080 when the application is ready.
echo In Docker Desktop, look for the project named airframe.
pause
