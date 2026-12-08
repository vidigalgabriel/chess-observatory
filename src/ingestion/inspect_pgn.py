## Verificando arquivo

from pathlib import Path

import chess.pgn

PGN_PATH = Path(
    "/home/gabriel-vidigal/Downloads/LumbrasGigabase_OTB_TrustedIdentity.pgn"
)

with PGN_PATH.open("r", encoding="utf-8", errors="replace") as pgn:
    for i in range(5):
        game = chess.pgn.read_game(pgn)

        if game is None:
            break

        print(f"\n--- Partida {i + 1} ---")

        for key, value in game.headers.items():
            print(f"{key}: {value}")

        print("Movimentos:", game.end().board().fullmove_number)