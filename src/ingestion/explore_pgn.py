
import chess.pgn
from collections import Counter
from pathlib import Path

PGN_PATH = Path(
    "/home/gabriel-vidigal/Downloads/"
    "LumbrasGigabase_OTB_TrustedIdentity.pgn"
)

stats = {
    "total": 0,
    "results": Counter(),
    "eco": Counter(),
    "years": Counter(),
    "sources": Counter(),
    "missing_white_elo": 0,
    "missing_black_elo": 0,
    "missing_date": 0,
    "missing_eco": 0,
    "quality": Counter(),
}

with PGN_PATH.open("r", encoding="utf-8", errors="replace") as pgn:
    while True:
        game = chess.pgn.read_game(pgn)

        if game is None:
            break

        h = game.headers
        stats["total"] += 1

        stats["results"][h.get("Result", "?")] += 1
        stats["eco"][h.get("ECO", "?")] += 1
        stats["sources"][h.get("Source", "?")] += 1
        stats["quality"][h.get("SourceQuality", "?")] += 1

        date = h.get("Date", "")
        if len(date) >= 4 and date[:4].isdigit():
            stats["years"][date[:4]] += 1
        else:
            stats["missing_date"] += 1

        if not h.get("WhiteElo"):
            stats["missing_white_elo"] += 1

        if not h.get("BlackElo"):
            stats["missing_black_elo"] += 1

        if not h.get("ECO"):
            stats["missing_eco"] += 1

        if stats["total"] % 100_000 == 0:
            print(f"Partidas analisadas: {stats['total']:,}")

print("\n===== RELATÓRIO =====")
print("Total:", f"{stats['total']:,}")
print("Resultados:", stats["results"])
print("Fontes:", stats["sources"])
print("Qualidade:", stats["quality"])
print("Sem rating branco:", stats["missing_white_elo"])
print("Sem rating preto:", stats["missing_black_elo"])
print("Sem data:", stats["missing_date"])
print("Sem ECO:", stats["missing_eco"])

print("\nPrimeiros anos:", stats["years"].most_common(10))
print("Últimos anos:", stats["years"].most_common()[-10:])
print("ECO mais frequentes:", stats["eco"].most_common(20))
