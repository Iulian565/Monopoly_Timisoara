@echo off
cd /d "%~dp0"

start "Monopoly Timisoara Backend" cmd /k ""%~dp0start-backend.cmd""
start "Monopoly Timisoara Frontend" cmd /k ""%~dp0start-frontend.cmd""
