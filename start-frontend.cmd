@echo off
setlocal
cd /d "%~dp0frontend"

set PORT=3000
echo Eliberez portul %PORT%, daca este ocupat...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr /R /C:":%PORT% .*LISTENING"') do (
  taskkill /PID %%a /F >nul 2>nul
)

if not exist "node_modules\.bin\next.cmd" (
  npm.cmd install
)

npm.cmd run dev -- --hostname 127.0.0.1 --port %PORT%

echo.
echo Frontend-ul s-a oprit. Verifica mesajele de mai sus.
if /i not "%TERM_PROGRAM%"=="vscode" pause
