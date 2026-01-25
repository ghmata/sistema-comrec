@echo off
echo Iniciando Sistema ComRec...
echo.

if not exist ".venv" (
    echo Erro: Ambiente virtual nao encontrado!
    echo Execute: python -m venv .venv
    pause
    exit /b
)

call .venv\Scripts\activate

echo Instalando/Verificando dependencias...
pip install -r mysite/requirements.txt
echo.

echo Iniciando servidor Flask...
echo Acesso: http://127.0.0.1:5000
echo admin / admin
echo.

python mysite/app.py
pause
