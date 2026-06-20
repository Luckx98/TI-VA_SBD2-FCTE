"""Configuração reutilizável da SparkSession para análise de dados IMDb."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from pyspark.sql import SparkSession

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

MYSQL_JDBC_PACKAGE = "com.mysql:mysql-connector-j:8.3.0"


def criar_spark(app_name: str = "CineData_IMDb", mysql: bool = False) -> SparkSession:
    """Cria SparkSession local com suporte a CSV e, opcionalmente, JDBC (MySQL)."""
    builder = (
        SparkSession.builder.appName(app_name)
        .master("local[*]")
        .config("spark.sql.adaptive.enabled", "true")
        .config("spark.driver.memory", "2g")
    )

    if mysql:
        builder = builder.config("spark.jars.packages", MYSQL_JDBC_PACKAGE)

    java_home = os.getenv("JAVA_HOME")
    if java_home:
        os.environ["JAVA_HOME"] = java_home

    return builder.getOrCreate()


def jdbc_url() -> str:
    host = os.getenv("MYSQL_HOST", "127.0.0.1")
    port = os.getenv("MYSQL_PORT", "3306")
    database = os.getenv("MYSQL_DATABASE", "CineData_IMDb")
    return f"jdbc:mysql://{host}:{port}/{database}?useSSL=false&allowPublicKeyRetrieval=true"


def jdbc_properties() -> dict[str, str]:
    return {
        "user": os.getenv("MYSQL_USER", "root"),
        "password": os.getenv("MYSQL_PASSWORD", ""),
        "driver": "com.mysql.cj.jdbc.Driver",
    }
