@echo off
cd /d "%~dp0"
if not exist "venv\Scripts\python.exe" (
    echo Criando ambiente virtual...
    python -m venv venv
    venv\Scripts\pip.exe install -r requirements.txt
)
echo Iniciando monitoramento de e-mails de clientes...
venv\Scripts\python.exe main.py
pause
