
import chess.pgn
from pathlib import Path
from collections import Counter

for path in sorted(Path("data/players").glob("*.pgn")):
    names = Counter()
    dates = Counter()

    with path.open("r", encoding="utf-8", errors="replace") as f:
        while game := chess.pgn.read_game(f):
            names[game.headers.get("White", "")] += 1
            names[game.headers.get("Black", "")] += 1
            dates[game.headers.get("Date", "")] += 1

    print(f"\n{'=' * 60}")
    print(path.stem)

    print("\nNomes mais frequentes:")
    for name, count in names.most_common(10):
        print(f"{count:6} | {name}")

    print("\nDatas mais frequentes:")
    for value, count in dates.most_common(8):
        print(f"{count:6} | {value}")
