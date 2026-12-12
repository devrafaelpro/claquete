@echo off
setlocal
cd /d "%~dp0" || goto erro
set "PACOTE=C:\Users\Pablo Henrick\Documents\Codex\2026-11-22\new-chat\outputs\Claquete-integracao.bundle"
set "BASE=d884cd47e99b41b8329e3b21d74195c7efecf6d9"
set "ALVO=284674986c9bbba3a41509431fa483022790320e"
set "PY=venv\Scripts\python.exe"
set "RAMO="
set "ATUAL="
for /f %%B in ('git symbolic-ref --short HEAD') do set "RAMO=%%B"
if not "%RAMO%"=="main" goto estado
for /f %%H in ('git rev-parse HEAD') do set "ATUAL=%%H"
if "%ATUAL%"=="%ALVO%" goto testes
if not "%ATUAL%"=="%BASE%" goto estado
git diff --quiet HEAD -- || goto estado
git bundle verify "%PACOTE%" || goto erro
git fetch --no-tags --no-write-fetch-head "%PACOTE%" refs/heads/integracao/claquete || goto erro
git merge --ff-only "%ALVO%" || goto erro
:testes
git log -5 --oneline --no-decorate
"%PY%" manage.py check || goto erro
"%PY%" manage.py test || goto erro
echo Integracao e testes concluidos. Nenhum push realizado.
pause
exit /b 0
:estado
echo Confira a branch main, o commit atual e as alteracoes locais.
:erro
echo Operacao interrompida. Confira as mensagens acima.
git status -sb
pause
exit /b 1
