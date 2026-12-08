
import duckdb
import pandas as pd
import plotly.express as px

con = duckdb.connect()

GAMES = "data/processed/games_*.parquet"

# Extrai os dois primeiros movimentos de cada partida.
df = con.execute(f"""
    SELECT
        TRY_CAST(SUBSTRING(date, 1, 4) AS INTEGER) AS year,
        SPLIT_PART(moves, ' ', 1) AS white_move,
        SPLIT_PART(moves, ' ', 2) AS black_move
    FROM read_parquet('{GAMES}')
    WHERE date IS NOT NULL
      AND REGEXP_MATCHES(date, '^[0-9]{{4}}')
      AND moves IS NOT NULL
""").df()

# Considera somente partidas iniciadas com 1.e4.
df = df[df["white_move"] == "e2e4"].copy()

def classify(move):
    return {
        "e7e5": "1...e5",
        "c7c5": "1...c5 (Siciliana)",
        "e7e6": "1...e6 (Francesa)",
        "c7c6": "1...c6 (Caro-Kann)"
    }.get(move, "Outros")

df["response"] = df["black_move"].apply(classify)

# Agrupa por década e resposta.
df["decade"] = (df["year"] // 10) * 10

result = (
    df.groupby(["decade", "response"])
    .size()
    .reset_index(name="games")
)

result["popularity"] = (
    result["games"] /
    result.groupby("decade")["games"].transform("sum") * 100
)

result.to_parquet(
    "data/aggregated/first_e4_analysis.parquet",
    index=False
)

fig = px.line(
    result,
    x="decade",
    y="popularity",
    color="response",
    markers=True,
    title="Evolução histórica das respostas a 1.e4",
    labels={
        "decade": "Década",
        "popularity": "Popularidade (%)",
        "response": "Resposta das pretas"
    }
)

fig.update_layout(
    hovermode="x unified",
    yaxis_ticksuffix="%",
    template="plotly_white"
)

fig.write_html("data/aggregated/first_e4_analysis.html")

fig.show()

con.close()
