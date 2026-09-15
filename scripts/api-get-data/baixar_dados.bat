@echo off
echo =======================================================
echo    Extrator de Dados - Camara dos Deputados (UAST)
echo =======================================================
echo.

:: 1. Verifica se a pasta do ambiente virtual (venv) existe; se nao, cria.
if not exist "venv\" (
    echo [1/5] Criando o ambiente virtual (venv)... Isso pode levar alguns segundos.
    python -m venv venv
) else (
    echo [1/5] Ambiente virtual (venv) ja encontrado.
)

:: 2. Ativa o ambiente virtual para que o Python rode isolado do sistema
echo [2/5] Ativando o ambiente virtual...
call venv\Scripts\activate

:: 3. Atualiza o gerenciador de pacotes pip
echo [3/5] Atualizando o pip...
python -m pip install --upgrade pip -q

:: 4. Instala as bibliotecas necessarias listadas no requirements.txt
echo [4/5] Instalando dependencias...
pip install -r requirements.txt -q

:: 5. Executa o nosso script extrator de dados
echo [5/5] Executando o extrator...
echo -------------------------------------------------------
python main.py
echo -------------------------------------------------------

echo.
echo =======================================================
echo Processo concluido! Os dados estao na pasta correspondente.
echo =======================================================
pause