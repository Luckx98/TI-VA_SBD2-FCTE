#!/usr/bin/env python3
"""
Exemplo de análise com Apache Spark (PySpark).

Modos de uso:
  python scripts/analise_imdb.py --fonte csv
  python scripts/analise_imdb.py --fonte mysql
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from config.spark_session import criar_spark, jdbc_properties, jdbc_url
from pyspark.sql import functions as F

CSV_PATH = PROJECT_ROOT / "world_imdb_movies_top_movies_per_year.csv"


def analisar_csv(spark):
    print(f"\n=== Análise do CSV: {CSV_PATH.name} ===\n")

    df = (
        spark.read.option("header", True)
        .option("inferSchema", True)
        .csv(str(CSV_PATH))
    )

    total = df.count()
    print(f"Total de filmes no CSV: {total:,}")

    print("\n--- Média de rating IMDb por década ---")
    (
        df.withColumn("decada", (F.col("year") / 10).cast("int") * 10)
        .groupBy("decada")
        .agg(
            F.round(F.avg("rating_imdb"), 2).alias("media_rating"),
            F.count("*").alias("qtd_filmes"),
        )
        .orderBy("decada")
        .show(20, truncate=False)
    )

    print("\n--- Top 10 países com mais filmes ---")
    (
        df.groupBy("country_origin")
        .count()
        .orderBy(F.desc("count"))
        .limit(10)
        .show(truncate=False)
    )

    print("\n--- Filmes com indicação ao Oscar (oscar = 1) ---")
    df.filter(F.col("oscar") == 1).select("title", "year", "rating_imdb", "director").show(
        10, truncate=False
    )


def analisar_mysql(spark):
    print("\n=== Análise do MySQL: CineData_IMDb ===\n")

    props = jdbc_properties()
    url = jdbc_url()

    filme = spark.read.jdbc(url, "FILME", properties=props)
    genero = spark.read.jdbc(url, "GENERO", properties=props)
    filme_genero = spark.read.jdbc(url, "FILME_GENERO", properties=props)
    avaliacao = spark.read.jdbc(url, "AVALIACAO", properties=props)

    print(f"Filmes: {filme.count():,}")
    print(f"Gêneros: {genero.count():,}")
    print(f"Relações filme-gênero: {filme_genero.count():,}")
    print(f"Avaliações: {avaliacao.count():,}")

    print("\n--- Média de nota por gênero ---")
    (
        filme_genero.join(genero, "idGenero")
        .join(avaliacao, "idFilme")
        .groupBy("nomeGenero")
        .agg(
            F.round(F.avg("nota"), 2).alias("media_nota"),
            F.count("*").alias("qtd_avaliacoes"),
        )
        .orderBy(F.desc("media_nota"))
        .show(15, truncate=False)
    )

    print("\n--- Filmes por ano de lançamento (últimos 15 anos com dados) ---")
    (
        filme.groupBy("anoLancamento")
        .count()
        .orderBy(F.desc("anoLancamento"))
        .limit(15)
        .show(truncate=False)
    )


def main():
    parser = argparse.ArgumentParser(description="Análise IMDb com PySpark")
    parser.add_argument(
        "--fonte",
        choices=["csv", "mysql"],
        default="csv",
        help="Fonte de dados: arquivo CSV local ou tabelas MySQL",
    )
    parser.add_argument(
        "--pular-verificacao-mysql",
        action="store_true",
        help="Ignora a checagem de conexão MySQL (não recomendado)",
    )
    args = parser.parse_args()

    if args.fonte == "mysql" and not args.pular_verificacao_mysql:
        check = subprocess.run(
            [sys.executable, str(PROJECT_ROOT / "scripts/verificar_mysql.py")],
            check=False,
        )
        if check.returncode != 0:
            sys.exit(1)

    spark = criar_spark(mysql=(args.fonte == "mysql"))
    try:
        if args.fonte == "csv":
            analisar_csv(spark)
        else:
            analisar_mysql(spark)
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
