#!/usr/bin/env bash
# Cria e popula o banco CineData_IMDb (requer MySQL rodando).
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SQL_DIR="$ROOT/../tibd/ti-bd_scriptsBasicos_LucasBarboza_190091720"

FISICO="$SQL_DIR/ti-bd_FISICO_LucasBarboza_190091720.sql"
POPULA="$SQL_DIR/ti-bd_POPULA_LucasBarboza_190091720.sql"

if [[ ! -f "$FISICO" ]]; then
  echo "Script não encontrado: $FISICO"
  exit 1
fi

echo "==> Criando estrutura (DDL)..."
mysql -u root -p < "$FISICO"

echo "==> Populando dados (pode demorar alguns minutos)..."
mysql -u root -p < "$POPULA"

echo "==> Verificando tabelas..."
mysql -u root -p -e "USE CineData_IMDb; SHOW TABLES; SELECT COUNT(*) AS filmes FROM FILME;"

echo ""
echo "Banco pronto. Agora rode:"
echo "  python scripts/analise_imdb.py --fonte mysql"
