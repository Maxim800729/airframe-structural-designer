@echo off
setlocal
cd /d "%~dp0"
set "AIRFRAME_DOCKER=docker"
if exist "%ProgramFiles%\Docker\Docker\resources\bin\docker.exe" set "AIRFRAME_DOCKER=%ProgramFiles%\Docker\Docker\resources\bin\docker.exe"

if not exist "target\airframe-structural-designer-0.2.0-SNAPSHOT.jar" (
  echo Packaged application is missing from target. Build the application first.
  pause
  exit /b 1
)
"%AIRFRAME_DOCKER%" image inspect airframe-structural-designer:0.2.0 >nul 2>&1
if errorlevel 1 (
  echo Cannot find the existing Airframe runtime image or connect to Docker.
  echo Start Docker Desktop and use the same Docker context as your running Airframe container.
  pause
  exit /b 1
)

if not exist "target\docker-ready" mkdir "target\docker-ready"
copy /y "target\airframe-structural-designer-0.2.0-SNAPSHOT.jar" "target\docker-ready\airframe.jar" >nul
if errorlevel 1 goto failed
copy /y "Dockerfile.ready" "target\docker-ready\Dockerfile" >nul
if errorlevel 1 goto failed

echo Updating Docker from the packaged application. No Maven downloads.
"%AIRFRAME_DOCKER%" compose -p airframe -f compose.yaml -f compose.ready.yaml up --build --pull never -d
if errorlevel 1 goto failed

echo Waiting for the updated page...
for /L %%i in (1,1,25) do (
  powershell -NoProfile -Command "try { $response = Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:8080/i18n.js' -TimeoutSec 2; if ($response.StatusCode -eq 200 -and $response.Content.Contains('airframe.language')) { exit 0 } } catch {}; exit 1" >nul 2>&1
  if not errorlevel 1 goto ready
  timeout /t 2 /nobreak >nul
)
echo The container started, but the updated page did not respond in time.
echo Check its logs with Docker Desktop, then open http://localhost:8080.
pause
exit /b 1

:ready
echo Updated page verified. Open http://localhost:8080 and press Ctrl+F5.
echo RU / EN is in the top-right corner.
pause
exit /b 0

:failed
echo Airframe update failed. Read the error above.
pause
exit /b 1
