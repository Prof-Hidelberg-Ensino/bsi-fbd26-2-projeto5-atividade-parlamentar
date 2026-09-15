#!/bin/bash

echo "======================================================="
echo "   Extrator de Dados - Camara dos Deputados (UAST)     "
echo "======================================================="
echo ""

# Verifica se a pasta venv existe
if [ ! -d "venv" ]; then
    echo "[1/4] Criando ambiente virtual (venv)..."
    python3 -m venv venv
else
    echo "[1/4] Ambiente virtual já existe."
fi

echo "[2/4] Ativando ambiente virtual..."
source venv/bin/activate

echo "[3/4] Instalando dependencias (requests)..."
pip install -r requirements.txt -q

echo "[4/4] Executando o extrator..."
echo "-------------------------------------------------------"
python3 main.py
echo "-------------------------------------------------------"

echo ""
echo "Processo concluído!"