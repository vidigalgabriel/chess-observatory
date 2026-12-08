
import csv
import io
from pathlib import Path

import chess
import chess.pgn
import pandas as pd

SOURCE_DIR = Path("data/chess-openings")
OUTPUT_DIR = Path("data/processed")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

records = []
errors = 0

for file in sorted(SOURCE_DIR.glob("*.tsv")):
    print(f"Processando {file.name}...")

    with file.open(encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")

        for row in reader:
            try:
                game = chess.pgn.read_game(
                    io.StringIO(row["pgn"])
                )

                if game is None or game.errors:
                    errors += 1
                    continue

                board = game.board()
                uci_moves = []

                for move in game.mainline_moves():
                    uci_moves.append(move.uci())
                    board.push(move)

                records.append({
                    "eco": row["eco"],
                    "name": row["name"],
                    "pgn": row["pgn"],
                    "uci": " ".join(uci_moves),
                    "ply_count": len(uci_moves)
                })

            except Exception:
                errors += 1

df = pd.DataFrame(records)

df = df.drop_duplicates(
    subset=["eco", "name", "uci"]
)

output = OUTPUT_DIR / "opening_reference.parquet"

df.to_parquet(
    output,
    index=False,
    compression="zstd"
)

print("\n=== REFERÊNCIA CONSTRUÍDA ===")
print(f"Linhas: {len(df):,}")
print(f"Erros: {errors:,}")
print(f"Arquivos de origem: 5")
print(f"Saída: {output}")

print("\nAmostra:")
print(df.head(10).to_string(index=False))
