@echo off
setlocal EnableExtensions

:: Resolve project root from this script's location (no trailing backslash)
set "ROOT=%~dp0"
if "%ROOT:~-1%"=="\" set "ROOT=%ROOT:~0,-1%"

echo ============================================================
echo   Digit AI - Handwritten Digit Recognition Launcher
echo ============================================================
echo Project Root: %ROOT%
echo.

:: ------------------------------------------------------------
:: 1. Validate required directories and executables
:: ------------------------------------------------------------
if not exist "%ROOT%\backend" (
    echo [ERROR] Backend directory not found: "%ROOT%\backend"
    echo Please ensure start.bat is located at the root of the Digit AI project.
    pause
    exit /b 1
)

if not exist "%ROOT%\backend\venv\Scripts\python.exe" (
    echo [ERROR] Python virtual environment not found at:
    echo         "%ROOT%\backend\venv\Scripts\python.exe"
    echo Please create the virtual environment and install backend dependencies first.
    echo See README.md for setup instructions.
    pause
    exit /b 1
)

if not exist "%ROOT%\backend\venv\Scripts\uvicorn.exe" (
    echo [ERROR] Uvicorn executable not found at:
    echo         "%ROOT%\backend\venv\Scripts\uvicorn.exe"
    echo Please install backend dependencies: pip install -r backend\requirements.txt
    pause
    exit /b 1
)

if not exist "%ROOT%\frontend" (
    echo [ERROR] Frontend directory not found: "%ROOT%\frontend"
    echo Please ensure start.bat is located at the root of the Digit AI project.
    pause
    exit /b 1
)

where npm >nul 2>&1
if errorlevel 1 (
    echo [ERROR] npm was not found in your system PATH.
    echo Please install Node.js ^(v18+^) and restart your terminal.
    pause
    exit /b 1
)

if not exist "%ROOT%\frontend\node_modules" (
    echo [ERROR] Frontend dependencies not found: "%ROOT%\frontend\node_modules"
    echo Please run "npm install" inside the frontend folder first.
    pause
    exit /b 1
)

if not exist "%ROOT%\backend\models\digit_model.keras" (
    echo [WARNING] Trained model not found at "%ROOT%\backend\models\digit_model.keras".
    echo           Predictions will be unavailable until you run:
    echo           cd backend ^&^& .\venv\Scripts\python.exe -m app.ml.train
    echo.
)

:: ------------------------------------------------------------
:: 2. Start Backend on 127.0.0.1:8000 (skip if port already in use)
:: ------------------------------------------------------------
netstat -ano | findstr /R /C:":8000 .*LISTENING" >nul 2>&1
if not errorlevel 1 (
    echo [INFO] Port 8000 is already in use. Skipping duplicate Backend launch.
) else (
    echo [START] Launching FastAPI Backend on http://127.0.0.1:8000 ...
    start "Digit AI - Backend" cmd /k "title Digit AI - Backend && cd /d "%ROOT%\backend" && "%ROOT%\backend\venv\Scripts\uvicorn.exe" app.main:app --host 127.0.0.1 --port 8000"
)

:: ------------------------------------------------------------
:: 3. Start Frontend on port 5173 (skip if port already in use)
:: ------------------------------------------------------------
netstat -ano | findstr /R /C:":5173 .*LISTENING" >nul 2>&1
if not errorlevel 1 (
    echo [INFO] Port 5173 is already in use. Skipping duplicate Frontend launch.
) else (
    echo [START] Launching React/Vite Frontend on http://localhost:5173 ...
    start "Digit AI - Frontend" cmd /k "title Digit AI - Frontend && cd /d "%ROOT%\frontend" && npm run dev"
)

:: ------------------------------------------------------------
:: 4. Wait briefly for services to listen, then open browser
:: ------------------------------------------------------------
echo.
echo Waiting for Digit AI services to become ready...
set /a TRIES=0
:wait_loop
set /a TRIES+=1
set "BE_UP=0"
set "FE_UP=0"
netstat -ano | findstr /R /C:":8000 .*LISTENING" >nul 2>&1 && set "BE_UP=1"
netstat -ano | findstr /R /C:":5173 .*LISTENING" >nul 2>&1 && set "FE_UP=1"

if "%BE_UP%"=="1" if "%FE_UP%"=="1" goto services_ready
if %TRIES% GEQ 30 goto services_ready
ping -n 2 127.0.0.1 >nul
goto wait_loop

:services_ready
echo.
echo ============================================================
echo   Digit AI is running!
echo   Frontend : http://localhost:5173
echo   Backend  : http://127.0.0.1:8000
echo   API Docs : http://127.0.0.1:8000/docs
echo.
echo   To stop the servers, run stop.bat or close both windows.
echo ============================================================
echo.

if /I not "%~1"=="--no-browser" (
    start "" "http://localhost:5173"
)

ping -n 3 127.0.0.1 >nul
exit /b 0
