@echo off
setlocal
cd /d "%~dp0"
title Claquete - servidor local
set "PY=venv\Scripts\python.exe"
if exist "%PY%" goto iniciar
set "PY=%USERPROFILE%\OneDrive\Desktop\projeto_final\claquete\venv\Scripts\python.exe"
if exist "%PY%" goto iniciar
set "PY=.venv\Scripts\python.exe"
if exist "%PY%" goto iniciar
echo Preparando o ambiente Python do Claquete...
python -m venv .venv || goto erro
"%PY%" -m pip install -r requirements.txt || goto erro
:iniciar
"%PY%" iniciar.py
if errorlevel 1 goto erro
exit /b 0
:erro
echo Nao foi possivel iniciar. Confira a mensagem acima.
pause
exit /b 1
