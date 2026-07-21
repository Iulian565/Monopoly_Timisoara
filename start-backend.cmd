@echo off
setlocal
cd /d "%~dp0backend"

set PORT=8000
echo Eliberez portul %PORT%, daca este ocupat...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr /R /C:":%PORT% .*LISTENING"') do (
  taskkill /PID %%a /F >nul 2>nul
)

if not exist ".venv\Scripts\python.exe" (
  py -m venv .venv
)

".venv\Scripts\python.exe" -m pip install -r requirements.txt
".venv\Scripts\python.exe" -m uvicorn app.main:app --host 127.0.0.1 --port %PORT%

echo.
echo Backend-ul s-a oprit. Verifica mesajele de mai sus.
if /i not "%TERM_PROGRAM%"=="vscode" pause
