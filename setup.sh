#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"

echo "==> Criando ambiente virtual..."
python3 -m venv .venv
source .venv/bin/activate

echo "==> Instalando dependências..."
pip install --upgrade pip -q
pip install -r requirements.txt -q

if [[ ! -f .env ]]; then
  cp .env.example .env
  echo "==> Arquivo .env criado a partir de .env.example (edite suas credenciais)."
fi

if [[ -z "${JAVA_HOME:-}" ]]; then
  if [[ -d /Library/Java/JavaVirtualMachines/openjdk-17.jdk/Contents/Home ]]; then
    export JAVA_HOME=/Library/Java/JavaVirtualMachines/openjdk-17.jdk/Contents/Home
    echo "==> JAVA_HOME definido para OpenJDK 17."
  else
    echo "AVISO: Java não encontrado. Instale com: brew install openjdk@17"
  fi
fi

echo ""
echo "Setup concluído. Para analisar o CSV:"
echo "  source .venv/bin/activate"
echo "  python scripts/analise_imdb.py --fonte csv"
