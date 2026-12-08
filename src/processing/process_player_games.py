
import re
import unicodedata
from datetime import date
from pathlib import Path

import chess.pgn
import pandas as pd
from tqdm import tqdm


ROOT = Path(__file__).resolve().parents[2]
INPUT_DIR = ROOT / "data" / "players"
OUTPUT_DIR = INPUT_DIR / "processed"

BIRTH_DATES = {
    "Alekhine": date(1892, 10, 31),
    "Anand": date(1969, 12, 11),
    "Botvinnik": date(1911, 8, 17),
    "Capablanca": date(1888, 11, 19),
    "Carlsen": date(1990, 11, 30),
    "Euwe": date(1901, 5, 20),
    "Fischer": date(1943, 3, 9),
    "Karpov": date(1951, 5, 23),
    "Kasparov": date(1963, 4, 13),
    "Kramnik": date(1975, 6, 25),
    "Lasker": date(1868, 12, 24),
    "Petrosian": date(1929, 6, 17),
    "Smyslov": date(1921, 3, 24),
    "Spassky": date(1937, 1, 30),
    "Steinitz": date(1836, 5, 14),
    "Tal": date(1936, 11, 9),
}

ALIASES = {
    "Alekhine": ["Alekhine, Alexander", "Alexander Alekhine"],
    "Anand": ["Anand, Viswanathan", "Viswanathan Anand", "Vishy Anand", "Anand,V"],
    "Botvinnik": ["Botvinnik, Mikhail", "Mikhail Botvinnik"],
    "Capablanca": ["Capablanca, Jose Raul", "Jose Raul Capablanca", "José Raúl Capablanca"],
    "Carlsen": ["Carlsen, Magnus", "Carlsen,Magnus", "Carlsen,M", "Magnus Carlsen"],
    "Euwe": ["Euwe, Max", "Max Euwe"],
    "Fischer": ["Fischer, Robert James", "Robert James Fischer", "Bobby Fischer"],
    "Karpov": ["Karpov, Anatoly", "Anatoly Karpov", "Karpov,Ana", "Karpov,An"],
    "Kasparov": ["Kasparov, Gary", "Gary Kasparov", "Garry Kasparov", "Kasparov,G"],
    "Kramnik": ["Kramnik, Vladimir", "Vladimir Kramnik", "Kramnik,V"],
    "Lasker": ["Lasker, Emanuel", "Emanuel Lasker"],
    "Petrosian": ["Petrosian, Tigran V", "Petrosian, Tigran", "Tigran Petrosian"],
    "Smyslov": ["Smyslov, Vassily", "Vassily Smyslov", "Vasily Smyslov"],
    "Spassky": ["Spassky, Boris V", "Spassky, Boris", "Boris Spassky", "Spassky,B"],
    "Steinitz": ["Steinitz, William", "William Steinitz", "Wilhelm Steinitz"],
    "Tal": ["Tal, Mihail", "Mihail Tal", "Mikhail Tal"],
}


def normalize_name(name):
    name = unicodedata.normalize("NFKD", str(name))
    name = "".join(c for c in name if not unicodedata.combining(c))
    name = name.casefold()
    name = re.sub(r"[^a-z0-9 ]", " ", name)
    return " ".join(name.split())


NORMALIZED_ALIASES = {
    player: {normalize_name(alias) for alias in aliases}
    for player, aliases in ALIASES.items()
}


def is_player_name(name, player):
    return normalize_name(name) in NORMALIZED_ALIASES[player]


def parse_date(value):
    if not value:
        return None, None

    parts = value.strip().split(".")

    if len(parts) != 3 or not parts[0].isdigit():
        return None, None

    year = int(parts[0])

    if year < 1 or year > 9999:
        return None, None

    month_value = parts[1]
    day_value = parts[2]

    if month_value == "??":
        month = 7
        day = 1
        precision = "year"
    elif month_value.isdigit():
        month = int(month_value)

        if day_value == "??":
            day = 15
            precision = "month"
        elif day_value.isdigit():
            day = int(day_value)
            precision = "day"
        else:
            return None, None
    else:
        return None, None

    try:
        return date(year, month, day), precision
    except ValueError:
        return None, None


def calculate_age(game_date, birth_date):
    if game_date is None or game_date < birth_date:
        return None

    return round((game_date - birth_date).days / 365.2425, 2)


def get_player_result(result, color):
    if result == "1/2-1/2":
        return "Draw"

    if result == "*":
        return None

    if result not in ("1-0", "0-1"):
        return None

    player_won = (
        (result == "1-0" and color == "White")
        or (result == "0-1" and color == "Black")
    )

    return "Win" if player_won else "Loss"


def extract_game_data(game):
    board = game.board()

    moves_uci = []
    moves_san = []

    white_first_move = None
    black_first_move = None
    white_second_move = None
    black_second_move = None

    for ply, move in enumerate(game.mainline_moves()):
        san = board.san(move)
        uci = move.uci()

        moves_uci.append(uci)
        moves_san.append(san)

        if ply == 0:
            white_first_move = san
        elif ply == 1:
            black_first_move = san
        elif ply == 2:
            white_second_move = san
        elif ply == 3:
            black_second_move = san

        board.push(move)

    return {
        "moves_uci": " ".join(moves_uci),
        "moves_san": " ".join(moves_san),
        "white_first_move": white_first_move,
        "black_first_move": black_first_move,
        "white_second_move": white_second_move,
        "black_second_move": black_second_move,
        "ply_count": len(moves_uci),
    }


def process_player(path):
    player = path.stem
    birth_date = BIRTH_DATES[player]

    records = []
    unidentified = 0
    parse_errors = 0

    with path.open("r", encoding="utf-8", errors="replace") as pgn_file:
        progress = tqdm(desc=f"Processando {player}", unit="partidas")

        while True:
            game = chess.pgn.read_game(pgn_file)

            if game is None:
                break

            progress.update(1)

            if game.errors:
                parse_errors += len(game.errors)

            white = game.headers.get("White", "")
            black = game.headers.get("Black", "")

            if is_player_name(white, player):
                color = "White"
                opponent = black
            elif is_player_name(black, player):
                color = "Black"
                opponent = white
            else:
                unidentified += 1
                continue

            game_date, date_precision = parse_date(
                game.headers.get("Date")
            )

            age = calculate_age(game_date, birth_date)

            result = game.headers.get("Result", "*")
            player_result = get_player_result(result, color)

            moves = extract_game_data(game)

            records.append({
                "player": player,
                "opponent": opponent,
                "date": game_date,
                "date_precision": date_precision,
                "year": game_date.year if game_date else None,
                "age": age,
                "age_group": int(age // 5) * 5 if age is not None else None,
                "color": color,
                "player_result": player_result,
                "result": result,
                "white": white,
                "black": black,
                "white_elo": game.headers.get("WhiteElo"),
                "black_elo": game.headers.get("BlackElo"),
                "event": game.headers.get("Event"),
                "site": game.headers.get("Site"),
                "round": game.headers.get("Round"),
                "eco": game.headers.get("ECO"),
                "opening": game.headers.get("Opening"),
                "variation": game.headers.get("Variation"),
                "source_file": path.name,
                **moves,
            })

        progress.close()

    df = pd.DataFrame(records)

    if not df.empty:
        df["date"] = pd.to_datetime(df["date"])
        df["year"] = pd.array(df["year"], dtype="Int64")
        df["age_group"] = pd.array(df["age_group"], dtype="Int64")
        df["white_elo"] = pd.to_numeric(
            df["white_elo"], errors="coerce"
        ).astype("Int64")
        df["black_elo"] = pd.to_numeric(
            df["black_elo"], errors="coerce"
        ).astype("Int64")

    output_path = OUTPUT_DIR / f"{player}.parquet"
    df.to_parquet(output_path, index=False)

    print(
        f"{player}: {len(df):,} identificadas | "
        f"{unidentified:,} não identificadas | "
        f"{parse_errors:,} erros de leitura"
    )

    return df


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    files = sorted(
        path for path in INPUT_DIR.glob("*.pgn")
        if path.stem in BIRTH_DATES
    )

    print(f"Encontrados {len(files)} arquivos PGN.\n")

    all_data = []

    for path in files:
        df = process_player(path)

        if not df.empty:
            all_data.append(df)

    if all_data:
        combined = pd.concat(all_data, ignore_index=True)
    else:
        combined = pd.DataFrame()

    combined.to_parquet(
        OUTPUT_DIR / "all_players.parquet",
        index=False
    )

    print("\nProcessamento concluído.")
    print(f"Total de partidas identificadas: {len(combined):,}")
    print(f"Jogadores processados: {len(all_data)}")
    print(f"Partidas com idade: {combined['age'].notna().sum():,}")
    print(f"Arquivos salvos em: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
