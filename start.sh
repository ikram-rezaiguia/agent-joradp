#!/bin/bash

echo "=================================================="
echo "      DÉPLOIEMENT DU PROJET AGENT JORADP          "
echo "=================================================="

# Se placer dans la racine du projet
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
cd "$SCRIPT_DIR"

echo "1. Redémarrage du serveur FastAPI + Frontend..."
python3 backend/main.py
