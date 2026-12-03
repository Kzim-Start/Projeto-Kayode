@echo off
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (set "PY=python") else (set "PY=py -3")
%PY% -m pip install -r requirements.txt
if errorlevel 1 goto erro
%PY% iniciar.py
if errorlevel 1 goto erro
exit /b 0
:erro
echo Falha ao iniciar. Verifique a mensagem acima.
pause
exit /b 1
