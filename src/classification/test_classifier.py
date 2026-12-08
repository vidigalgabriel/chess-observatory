
import duckdb
import chess
import pandas as pd
from collections import defaultdict
from pathlib import Path

REFERENCE = "data/processed/opening_reference.parquet"
GAMES = "data/processed/games_*.parquet"
OUTPUT = Path("data/processed/classification_test_100k.parquet")

SAMPLE_SIZE = 100_000


def position_key(board):
    # Ignora contadores de meio-lance e número do lance.
    return " ".join(board.fen().split()[:4])


# 1. Construir índice de posições da referência Lichess
print("Construindo índice de aberturas...")

con = duckdb.connect()

reference = con.execute(f"""
    SELECT eco, name, uci
    FROM read_parquet('{REFERENCE}')
""").df()

position_index = defaultdict(list)

for row in reference.itertuples(index=False):
    board = chess.Board()
    moves = row.uci.split()

    try:
        for uci in moves:
            board.push_uci(uci)

        key = position_key(board)

        position_index[key].append({
            "eco": row.eco,
            "name": row.name,
            "depth": len(moves)
        })

    except ValueError:
        continue

print(f"Posições indexadas: {len(position_index):,}")


# 2. Ler uma amostra de partidas
print(f"\nLendo {SAMPLE_SIZE:,} partidas...")

games = con.execute(f"""
    SELECT game_id, moves
    FROM read_parquet('{GAMES}')
    ORDER BY game_id
    LIMIT {SAMPLE_SIZE}
""").df()


# 3. Classificar partidas
def classify(moves_text):
    board = chess.Board()
    best = None
    invalid = False

    for uci in moves_text.split():
        try:
            board.push_uci(uci)
        except ValueError:
            invalid = True
            break

        candidates = position_index.get(position_key(board), [])

        if candidates:
            deepest = max(c["depth"] for c in candidates)

            best_candidates = [
                c for c in candidates
                if c["depth"] == deepest
            ]

            unique = {
                (c["eco"], c["name"])
                for c in best_candidates
            }

            if len(unique) == 1:
                eco, name = next(iter(unique))
                best = {
                    "eco": eco,
                    "name": name,
                    "depth": deepest,
                    "status": "classified"
                }
            else:
                best = {
                    "eco": None,
                    "name": None,
                    "depth": deepest,
                    "status": "ambiguous"
                }

    if best is None:
        return {
            "eco": None,
            "name": None,
            "depth": 0,
            "status": "invalid" if invalid else "unclassified"
        }

    return best


print("\nClassificando partidas...")

results = []

for row in games.itertuples(index=False):
    classification = classify(row.moves or "")

    results.append({
        "game_id": row.game_id,
        **classification
    })

classified = pd.DataFrame(results)

classified.to_parquet(
    OUTPUT,
    index=False,
    compression="zstd"
)


# 4. Relatório
print("\n========== RESULTADO DO TESTE ==========")

print(f"Partidas analisadas: {len(classified):,}")

print("\nDistribuição:")
print(
    classified["status"]
    .value_counts()
    .to_string()
)

print("\nAberturas mais frequentes:")
print(
    classified[classified["status"] == "classified"]
    ["name"]
    .value_counts()
    .head(20)
    .to_string()
)

print(f"\nArquivo gerado: {OUTPUT}")

con.close()
