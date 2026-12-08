
import chess.pgn
import pandas as pd

from pathlib import Path
from tqdm import tqdm

INPUT = Path(
    "/home/gabriel-vidigal/Downloads/"
    "LumbrasGigabase_OTB_TrustedIdentity.pgn"
)

OUTPUT = Path("data/processed")
OUTPUT.mkdir(parents=True, exist_ok=True)

CHUNK_SIZE = 100_000

columns = [
    "game_id", "date", "event", "site", "round",
    "white", "black", "white_elo", "black_elo",
    "white_title", "black_title", "result", "eco",
    "source", "source_quality",
    "identity_white", "identity_black",
    "moves", "ply_count", "parse_error"
]

records = []
game_id = 0
chunk_id = 0
errors = 0

def save_chunk():
    global records, chunk_id

    if not records:
        return

    df = pd.DataFrame(records, columns=columns)

    df.to_parquet(
        OUTPUT / f"games_{chunk_id:04d}.parquet",
        index=False,
        compression="zstd"
    )

    print(f"Arquivo salvo: games_{chunk_id:04d}.parquet")
    records = []
    chunk_id += 1


with INPUT.open("r", encoding="utf-8", errors="replace") as pgn:

    with tqdm(desc="Partidas processadas", unit=" partidas") as progress:

        while True:
            game = chess.pgn.read_game(pgn)

            if game is None:
                break

            game_id += 1
            headers = game.headers

            moves = " ".join(
                move.uci() for move in game.mainline_moves()
            )

            has_error = bool(game.errors)

            if has_error:
                errors += 1

            records.append({
                "game_id": game_id,
                "date": headers.get("Date"),
                "event": headers.get("Event"),
                "site": headers.get("Site"),
                "round": headers.get("Round"),
                "white": headers.get("White"),
                "black": headers.get("Black"),
                "white_elo": headers.get("WhiteElo"),
                "black_elo": headers.get("BlackElo"),
                "white_title": headers.get("WhiteTitle"),
                "black_title": headers.get("BlackTitle"),
                "result": headers.get("Result"),
                "eco": headers.get("ECO"),
                "source": headers.get("Source"),
                "source_quality": headers.get("SourceQuality"),
                "identity_white": headers.get("IdentityEvidenceWhite"),
                "identity_black": headers.get("IdentityEvidenceBlack"),
                "moves": moves,
                "ply_count": headers.get("PlyCount"),
                "parse_error": has_error
            })

            progress.update(1)

            if len(records) >= CHUNK_SIZE:
                save_chunk()

        save_chunk()

print("\nExtração concluída.")
print(f"Partidas: {game_id:,}")
print(f"Partidas com erros: {errors:,}")
print(f"Arquivos gerados: {chunk_id}")
