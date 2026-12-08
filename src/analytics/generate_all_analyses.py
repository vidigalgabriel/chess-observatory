
from pathlib import Path

import duckdb
import pandas as pd
import plotly.graph_objects as go

# ==========================================
# CONFIGURAÇÃO
# ==========================================

GAMES = "data/processed/games_*.parquet"

OUTPUT = Path("data/aggregated")
TEMP = Path("data/processed/duckdb_tmp")

OUTPUT.mkdir(parents=True, exist_ok=True)
TEMP.mkdir(parents=True, exist_ok=True)

con = duckdb.connect()

con.execute("SET memory_limit = '3GB'")
con.execute(f"SET temp_directory = '{TEMP.resolve()}'")

# ==========================================
# PREPARAÇÃO DOS DADOS
# Uma única leitura dos Parquets
# ==========================================

print("Lendo partidas e preparando movimentos...")

moves = ", ".join(
    f"split_part(moves, ' ', {i}) AS p{i}"
    for i in range(1, 11)
)

con.execute(f"""
    CREATE TEMP TABLE base AS
    SELECT
        TRY_CAST(SUBSTRING(date, 1, 4) AS INTEGER) AS year,
        (TRY_CAST(SUBSTRING(date, 1, 4) AS INTEGER) // 10) * 10
            AS decade,
        result,
        {moves}
    FROM read_parquet('{GAMES}')
    WHERE date IS NOT NULL
      AND REGEXP_MATCHES(date, '^[0-9]{{4}}')
      AND result IN ('1-0', '0-1', '1/2-1/2')
""")

total = con.execute(
    "SELECT COUNT(*) FROM base"
).fetchone()[0]

print(f"Partidas elegíveis: {total:,}")

# ==========================================
# DEFINIÇÃO DAS ANÁLISES
# ==========================================

analyses = {

    "01_first_move": (
        "TRUE",
        """
        CASE
            WHEN p1 = 'e2e4' THEN '1.e4'
            WHEN p1 = 'd2d4' THEN '1.d4'
            WHEN p1 = 'c2c4' THEN '1.c4'
            WHEN p1 = 'g1f3' THEN '1.Nf3'
            ELSE 'Outros'
        END
        """
    ),

    "02_e4_responses": (
        "p1 = 'e2e4'",
        """
        CASE
            WHEN p2 = 'e7e5' THEN '1...e5'
            WHEN p2 = 'c7c5' THEN 'Siciliana'
            WHEN p2 = 'e7e6' THEN 'Francesa'
            WHEN p2 = 'c7c6' THEN 'Caro-Kann'
            ELSE 'Outros'
        END
        """
    ),

    "03_d4_responses": (
        "p1 = 'd2d4'",
        """
        CASE
            WHEN p2 = 'g8f6' THEN '1...Nf6'
            WHEN p2 = 'd7d5' THEN '1...d5'
            WHEN p2 = 'f7f5' THEN 'Holandesa'
            WHEN p2 = 'e7e6' THEN '1...e6'
            WHEN p2 = 'c7c5' THEN '1...c5'
            ELSE 'Outros'
        END
        """
    ),

    "04_c4_responses": (
        "p1 = 'c2c4'",
        """
        CASE
            WHEN p2 = 'e7e5' THEN '1...e5'
            WHEN p2 = 'c7c5' THEN '1...c5'
            WHEN p2 = 'g8f6' THEN '1...Nf6'
            ELSE 'Outros'
        END
        """
    ),

    "05_nf3_responses": (
        "p1 = 'g1f3'",
        """
        CASE
            WHEN p2 = 'g8f6' THEN '1...Nf6'
            WHEN p2 = 'd7d5' THEN '1...d5'
            WHEN p2 = 'c7c5' THEN '1...c5'
            ELSE 'Outros'
        END
        """
    ),

    "06_sicilian_variants": (
        "p1 = 'e2e4' AND p2 = 'c7c5'",
        """
        CASE
            WHEN p3 = 'c2c3' THEN 'Alapin'

            WHEN p3 = 'b1c3' THEN 'Siciliana Fechada'

            WHEN p3 = 'g1f3'
             AND p4 = 'd7d6'
             AND p5 = 'd2d4'
             AND p6 = 'c5d4'
             AND p7 = 'f3d4'
             AND p8 = 'g8f6'
             AND p9 = 'b1c3'
             AND p10 = 'a7a6'
                THEN 'Najdorf'

            WHEN p3 = 'g1f3'
             AND p4 = 'd7d6'
             AND p5 = 'd2d4'
             AND p6 = 'c5d4'
             AND p7 = 'f3d4'
             AND p8 = 'g8f6'
             AND p9 = 'b1c3'
             AND p10 = 'g7g6'
                THEN 'Dragão'

            WHEN p3 = 'g1f3'
             AND p4 = 'b8c6'
             AND p5 = 'd2d4'
             AND p6 = 'c5d4'
             AND p7 = 'f3d4'
             AND p8 = 'g8f6'
             AND p9 = 'b1c3'
             AND p10 = 'e7e5'
                THEN 'Sveshnikov'

            WHEN p3 = 'g1f3'
             AND p4 = 'd7d6'
             AND p5 = 'd2d4'
             AND p6 = 'c5d4'
             AND p7 = 'f3d4'
             AND p8 = 'g8f6'
             AND p9 = 'b1c3'
             AND p10 = 'e7e6'
                THEN 'Scheveningen'

            WHEN p3 = 'g1f3'
             AND p4 = 'e7e6'
             AND p5 = 'd2d4'
             AND p6 = 'c5d4'
             AND p7 = 'f3d4'
             AND p8 = 'b8c6'
                THEN 'Taimanov'

            WHEN p3 = 'g1f3'
             AND p4 = 'e7e6'
             AND p5 = 'd2d4'
             AND p6 = 'c5d4'
             AND p7 = 'f3d4'
             AND p8 = 'a7a6'
                THEN 'Kan'

            ELSE 'Outras Sicilianas'
        END
        """
    ),

    "07_french_variants": (
        "p1 = 'e2e4' AND p2 = 'e7e6' AND p3 = 'd2d4' AND p4 = 'd7d5'",
        """
        CASE
            WHEN p5 = 'e4e5' THEN 'Avanço'
            WHEN p5 = 'e4d5' THEN 'Troca'
            WHEN p5 = 'b1d2' THEN 'Tarrasch'
            WHEN p5 = 'b1c3' AND p6 = 'f8b4' THEN 'Winawer'
            WHEN p5 = 'b1c3' AND p6 = 'g8f6' THEN 'Clássica'
            ELSE 'Outras Francesas'
        END
        """
    ),

    "08_caro_kann_variants": (
        "p1 = 'e2e4' AND p2 = 'c7c6' AND p3 = 'd2d4' AND p4 = 'd7d5'",
        """
        CASE
            WHEN p5 = 'e4e5' THEN 'Avanço'

            WHEN p5 = 'e4d5'
             AND p6 = 'c6d5'
             AND p7 = 'c2c4'
                THEN 'Panov-Botvinnik'

            WHEN p5 = 'e4d5' THEN 'Troca'

            WHEN p5 = 'b1c3' THEN 'Clássica'

            ELSE 'Outras Caro-Kann'
        END
        """
    ),

    "09_open_games": (
        "p1 = 'e2e4' AND p2 = 'e7e5'",
        """
        CASE
            WHEN p3 = 'g1f3' AND p4 = 'b8c6'
             AND p5 = 'f1b5' THEN 'Ruy Lopez'

            WHEN p3 = 'g1f3' AND p4 = 'b8c6'
             AND p5 = 'f1c4' THEN 'Italiana'

            WHEN p3 = 'g1f3' AND p4 = 'b8c6'
             AND p5 = 'd2d4' THEN 'Escocesa'

            WHEN p3 = 'b1c3' THEN 'Vienna'

            WHEN p3 = 'f1c4' THEN 'Bishop Opening'

            WHEN p3 = 'f2f4' THEN 'King’s Gambit'

            ELSE 'Outras 1.e4 e5'
        END
        """
    ),

    "10_d4_openings": (
        "p1 = 'd2d4'",
        """
        CASE
            WHEN p2 = 'd7d5'
             AND p3 = 'c2c4'
             AND p4 = 'd5c4'
                THEN 'Queen’s Gambit Accepted'

            WHEN p2 = 'd7d5'
             AND p3 = 'c2c4'
             AND p4 = 'e7e6'
                THEN 'Queen’s Gambit Declined'

            WHEN p2 = 'd7d5'
             AND p3 = 'c2c4'
             AND p4 = 'c7c6'
                THEN 'Slav Defense'

            WHEN p2 = 'g8f6'
             AND p3 = 'c2c4'
             AND p4 = 'e7e6'
             AND p5 = 'b1c3'
             AND p6 = 'f8b4'
                THEN 'Nimzo-Indian'

            WHEN p2 = 'g8f6'
             AND p3 = 'c2c4'
             AND p4 = 'g7g6'
             AND p5 = 'b1c3'
             AND p6 = 'd7d5'
                THEN 'Grünfeld'

            WHEN p2 = 'g8f6'
             AND p3 = 'c2c4'
             AND p4 = 'g7g6'
             AND p5 = 'b1c3'
             AND p6 = 'f8g7'
                THEN 'King’s Indian'

            WHEN p2 = 'g8f6'
             AND p3 = 'c2c4'
             AND p4 = 'c7c5'
                THEN 'Benoni'

            ELSE 'Outras 1.d4'
        END
        """
    )
}

# ==========================================
# AGREGAR MÉTRICAS
# ==========================================

all_results = []

for analysis_name, (condition, category_case) in analyses.items():

    print(f"\nAnalisando: {analysis_name}")

    query = f"""
        SELECT
            decade,
            {category_case} AS category,
            COUNT(*) AS games,

            SUM(CASE WHEN result = '1-0'
                THEN 1 ELSE 0 END) AS white_wins,

            SUM(CASE WHEN result = '1/2-1/2'
                THEN 1 ELSE 0 END) AS draws

        FROM base
        WHERE {condition}

        GROUP BY decade, category
        ORDER BY decade, category
    """

    df = con.execute(query).df()

    if df.empty:
        print("Sem dados.")
        continue

    df["analysis"] = analysis_name

    df["popularity"] = (
        df["games"] /
        df.groupby("decade")["games"].transform("sum") * 100
    )

    df["white_score"] = (
        (df["white_wins"] + 0.5 * df["draws"])
        / df["games"] * 100
    )

    df["draw_rate"] = (
        df["draws"] / df["games"] * 100
    )

    all_results.append(df)

# ==========================================
# SALVAR BASE AGREGADA
# ==========================================

final_df = pd.concat(all_results, ignore_index=True)

final_df.to_parquet(
    OUTPUT / "all_analyses.parquet",
    index=False,
    compression="zstd"
)

final_df.to_csv(
    OUTPUT / "all_analyses.csv",
    index=False
)

print("\nBase agregada salva.")

# ==========================================
# GERAR GRÁFICOS
# ==========================================

metrics = {
    "popularity": "Popularidade (%)",
    "white_score": "White Score (%)",
    "draw_rate": "Draw Rate (%)"
}

for analysis_name in analyses:

    df = final_df[
        final_df["analysis"] == analysis_name
    ].copy()

    if df.empty:
        continue

    categories = sorted(df["category"].unique())

    fig = go.Figure()

    for metric_index, (metric, label) in enumerate(metrics.items()):

        for category in categories:

            subset = df[df["category"] == category].sort_values("decade")

            fig.add_trace(go.Scatter(
                x=subset["decade"],
                y=subset[metric],
                name=category,
                mode="lines+markers",
                visible=(metric_index == 0),
                legendgroup=category
            ))

    buttons = []

    total_traces = len(categories)

    for metric_index, (metric, label) in enumerate(metrics.items()):

        visibility = []

        for i in range(3):
            visibility.extend(
                [i == metric_index] * total_traces
            )

        buttons.append({
            "label": label,
            "method": "update",
            "args": [
                {"visible": visibility},
                {"yaxis": {"title": label}}
            ]
        })

    fig.update_layout(
        title=analysis_name.replace("_", " ").title(),
        xaxis_title="Década",
        yaxis_title="Popularidade (%)",
        template="plotly_white",
        hovermode="x unified",
        updatemenus=[{
            "buttons": buttons,
            "direction": "right",
            "x": 0,
            "y": 1.18,
            "showactive": True
        }],
        legend_title="Categoria"
    )

    output_file = OUTPUT / f"{analysis_name}.html"

    fig.write_html(
        output_file,
        include_plotlyjs=True
    )

    print(f"Gráfico gerado: {output_file}")

# ==========================================
# FINALIZAÇÃO
# ==========================================

con.close()

print("\n================================")
print("TODAS AS ANÁLISES CONCLUÍDAS")
print("================================")
print(f"Partidas consideradas: {total:,}")
print(f"Análises: {len(analyses)}")
print(f"Gráficos: {len(list(OUTPUT.glob('*.html')))}")
print(f"Diretório: {OUTPUT}")
