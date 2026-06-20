#!/usr/bin/env python3
"""Verifica se o MySQL está acessível antes de rodar o Spark."""

from __future__ import annotations

import socket
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from dotenv import load_dotenv
import os

load_dotenv(PROJECT_ROOT / ".env")

HOST = os.getenv("MYSQL_HOST", "127.0.0.1")
PORT = int(os.getenv("MYSQL_PORT", "3306"))
USER = os.getenv("MYSQL_USER", "root")
PASSWORD = os.getenv("MYSQL_PASSWORD", "")
DATABASE = os.getenv("MYSQL_DATABASE", "CineData_IMDb")


def porta_aberta() -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(3)
        return sock.connect_ex((HOST, PORT)) == 0


def credenciais_ok() -> bool:
    if PASSWORD in ("", "sua_senha"):
        return False
    try:
        import mysql.connector  # type: ignore
    except ImportError:
        return True  # pula teste de login se pacote não instalado

    try:
        conn = mysql.connector.connect(
            host=HOST,
            port=PORT,
            user=USER,
            password=PASSWORD,
            database=DATABASE,
        )
        conn.close()
        return True
    except Exception:
        return False


def main() -> int:
    print(f"Verificando MySQL em {HOST}:{PORT} ...")

    if not porta_aberta():
        print("\nERRO: MySQL não está rodando (Connection refused).")
        print("\nComo iniciar no macOS (instalação oficial em /usr/local/mysql):")
        print("  1. Abra Ajustes do Sistema → MySQL → Start MySQL Server")
        print("  2. Ou no terminal:")
        print("     sudo /usr/local/mysql/support-files/mysql.server start")
        print("\nDepois confira:")
        print("  mysql -u root -p -e \"SELECT 1;\"")
        return 1

    print("OK: servidor MySQL respondendo na porta 3306.")

    if PASSWORD in ("", "sua_senha"):
        print("\nAVISO: edite o arquivo .env e defina MYSQL_PASSWORD com sua senha real.")
        return 1

    try:
        import mysql.connector  # noqa: F401
    except ImportError:
        print("Dica: pip install mysql-connector-python para validar login e banco.")
        return 0

    try:
        import mysql.connector

        mysql.connector.connect(
            host=HOST, port=PORT, user=USER, password=PASSWORD
        ).close()
    except mysql.connector.Error as exc:
        print(f"\nERRO de autenticação: {exc}")
        print("Corrija MYSQL_USER e MYSQL_PASSWORD no arquivo .env")
        return 1

    try:
        import mysql.connector

        mysql.connector.connect(
            host=HOST,
            port=PORT,
            user=USER,
            password=PASSWORD,
            database=DATABASE,
        ).close()
        print(f"OK: banco '{DATABASE}' acessível.")
    except mysql.connector.Error:
        print(f"\nAVISO: banco '{DATABASE}' não existe ou está vazio.")
        print("Execute: bash scripts/preparar_banco.sh")
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
