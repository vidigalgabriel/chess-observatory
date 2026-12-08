
import duckdb
from pathlib import Path

PARQUET_PATH = "data/processed/*.parquet"

con = duckdb.connect()

print("\n========== VALIDAÇÃO DA BASE ==========\n")

# 1. Total de partidas
total = con.execute(f"""
    SELECT COUNT(*)
    FROM read_parquet('{PARQUET_PATH}')
""").fetchone()[0]

print(f"Total de partidas: {total:,}")


# 2. Partidas com erros
print("\n========== PARTIDAS COM ERROS ==========\n")

result = con.execute(f"""
    SELECT
        parse_error,
        COUNT(*) AS total
    FROM read_parquet('{PARQUET_PATH}')
    GROUP BY parse_error
    ORDER BY parse_error
""").df()

print(result.to_string(index=False))


# 3. Distribuição dos resultados
print("\n========== RESULTADOS ==========\n")

result = con.execute(f"""
    SELECT
        result,
        COUNT(*) AS total,
        ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS percentage
    FROM read_parquet('{PARQUET_PATH}')
    GROUP BY result
    ORDER BY total DESC
""").df()

print(result.to_string(index=False))


# 4. Distribuição por década
print("\n========== PARTIDAS POR DÉCADA ==========\n")

result = con.execute(f"""
    SELECT
        SUBSTRING(date, 1, 3) || '0' AS decade,
        COUNT(*) AS total
    FROM read_parquet('{PARQUET_PATH}')
    WHERE date IS NOT NULL
      AND REGEXP_MATCHES(date, '^[0-9]{{4}}')
    GROUP BY decade
    ORDER BY decade
""").df()

print(result.to_string(index=False))


# 5. Ratings ausentes
print("\n========== RATINGS AUSENTES ==========\n")

result = con.execute(f"""
    SELECT
        COUNT(*) FILTER (
            WHERE white_elo IS NULL OR white_elo = ''
        ) AS missing_white,

        COUNT(*) FILTER (
            WHERE black_elo IS NULL OR black_elo = ''
        ) AS missing_black,

        COUNT(*) FILTER (
            WHERE white_elo IS NOT NULL AND white_elo != ''
        ) AS available_white,

        COUNT(*) FILTER (
            WHERE black_elo IS NOT NULL AND black_elo != ''
        ) AS available_black

    FROM read_parquet('{PARQUET_PATH}')
""").df()

print(result.to_string(index=False))


# 6. Fontes
print("\n========== FONTES ==========\n")

result = con.execute(f"""
    SELECT
        source,
        COUNT(*) AS total
    FROM read_parquet('{PARQUET_PATH}')
    GROUP BY source
    ORDER BY total DESC
    LIMIT 15
""").df()

print(result.to_string(index=False))


# 7. Distribuição de qualidade
print("\n========== QUALIDADE DAS FONTES ==========\n")

result = con.execute(f"""
    SELECT
        source_quality,
        COUNT(*) AS total
    FROM read_parquet('{PARQUET_PATH}')
    GROUP BY source_quality
    ORDER BY source_quality
""").df()

print(result.to_string(index=False))


# 8. ECO mais frequentes
print("\n========== ECO MAIS FREQUENTES ==========\n")

result = con.execute(f"""
    SELECT
        eco,
        COUNT(*) AS total
    FROM read_parquet('{PARQUET_PATH}')
    GROUP BY eco
    ORDER BY total DESC
    LIMIT 20
""").df()

print(result.to_string(index=False))


# 9. Quantidade e tamanho dos arquivos
print("\n========== ARQUIVOS PARQUET ==========\n")

files = list(Path("data/processed").glob("*.parquet"))

total_bytes = sum(file.stat().st_size for file in files)

print(f"Quantidade de arquivos: {len(files)}")
print(f"Tamanho total: {total_bytes / (1024 ** 2):.2f} MB")


# 10. Encerramento
con.close()

print("\n========== VALIDAÇÃO CONCLUÍDA ==========")
