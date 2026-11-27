@echo off
setlocal EnableExtensions

set "ROOT=%~dp0"
if "%ROOT:~-1%"=="\" set "ROOT=%ROOT:~0,-1%"

echo ============================================================
echo   Stopping Digit AI Servers
echo ============================================================
echo.

:: 1. Stop the launcher terminal windows and their child processes (/T)
taskkill /FI "WINDOWTITLE eq Digit AI - Backend*" /T /F >nul 2>&1
if not errorlevel 1 (
    echo [STOPPED] Digit AI - Backend window terminated.
)

taskkill /FI "WINDOWTITLE eq Digit AI - Frontend*" /T /F >nul 2>&1
if not errorlevel 1 (
    echo [STOPPED] Digit AI - Frontend window terminated.
)

:: 2. Safely check ports 8000 and 5173 for any remaining Digit AI processes only
powershell -NoProfile -Command ^
  "$root = '%ROOT%'.ToLower(); " ^
  "foreach ($port in 8000, 5173) { " ^
  "  $conns = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue; " ^
  "  foreach ($c in $conns) { " ^
  "    $p = Get-CimInstance Win32_Process -Filter ('ProcessId=' + $c.OwningProcess) -ErrorAction SilentlyContinue; " ^
  "    if ($p -and $p.CommandLine) { " ^
  "      $cmd = $p.CommandLine.ToLower(); " ^
  "      if ($cmd -like '*app.main:app*' -or $cmd -like ('*' + $root + '*')) { " ^
  "        Stop-Process -Id $p.ProcessId -Force -ErrorAction SilentlyContinue; " ^
  "        Write-Output ('[STOPPED] Cleaned up project process on port ' + $port + ' (PID ' + $p.ProcessId + ')'); " ^
  "      } " ^
  "    } " ^
  "  } " ^
  "}"

echo.
echo Done.
ping -n 2 127.0.0.1 >nul
exit /b 0
