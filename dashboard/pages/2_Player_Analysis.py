from pathlib import Path
import re

import pandas as pd
import plotly.express as px
import streamlit as st


ROOT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT_DIR / "data" / "players" / "processed"

WHITE_CATEGORIES = {
    "e4": "1.e4",
    "d4": "1.d4",
    "Nf3": "1.Nf3",
    "c4": "1.c4",
}

BLACK_CATEGORIES = {
    "e4": {
        "e5": "1...e5",
        "c5": "1...c5",
        "c6": "1...c6",
        "e6": "1...e6",
    },
    "d4": {
        "d5": "1...d5",
        "Nf6": "1...Nf6",
        "e6": "1...e6",
        "f5": "1...f5",
        "g6": "1...g6",
    },
    "c4": {
        "e5": "1...e5",
        "c5": "1...c5",
        "Nf6": "1...Nf6",
        "e6": "1...e6",
        "g6": "1...g6",
    },
}

COLUMN_CANDIDATES = {
    "player": [
        "player", "player_name", "champion",
        "champion_name", "world_champion",
    ],
    "white": ["white", "white_player"],
    "black": ["black", "black_player"],
    "opponent": ["opponent", "opponent_name", "adversary"],
    "color": [
        "color", "player_color", "champion_color",
        "side", "player_side",
    ],
    "date": ["date", "game_date"],
    "age": ["age", "player_age"],
    "precision": ["date_precision", "precision"],
    "result": [
        "player_result", "result_player", "champion_result",
        "result", "game_result",
    ],
    "white_first": [
        "first_move_white", "white_first_move",
        "white_first_move_san", "first_white_move",
    ],
    "black_first": [
        "first_move_black", "black_first_move",
        "black_first_move_san", "first_black_move",
    ],
    "moves_san": [
        "moves_san", "san_moves", "moves_algebraic",
        "san", "moves",
    ],
}


st.set_page_config(
    page_title="Análise de Jogadores | Chess Opening Observatory",
    page_icon="♟",
    layout="wide",
)


def find_column(df, candidates):
    for column in candidates:
        if column in df.columns:
            return column
    return None


def normalize_columns(df):
    df.columns = [
        str(column).strip().lower().replace(" ", "_")
        for column in df.columns
    ]
    return df


def parse_san_moves(value):
    if value is None or pd.isna(value):
        return []

    if isinstance(value, (list, tuple)):
        return [str(move).strip() for move in value if str(move).strip()]

    text = str(value).strip()

    if not text:
        return []

    tokens = text.split()
    moves = []

    for token in tokens:
        token = token.strip()

        if not token:
            continue

        if re.fullmatch(r"\d+\.(\.\.)?", token):
            continue

        token = re.sub(r"^\d+\.(\.\.)?", "", token)

        if not token:
            continue

        if token in {"1-0", "0-1", "1/2-1/2", "*"}:
            break

        if token.startswith("{") or token.startswith("("):
            continue

        if token in {"!", "?", "!!", "??", "!?", "?!"}:
            continue

        token = token.rstrip("!?+#")

        if token:
            moves.append(token)

    return moves


def normalize_move(value):
    if value is None or pd.isna(value):
        return ""

    move = str(value).strip()

    if not move:
        return ""

    move = move.replace("0-0", "O-O").replace("0-0-0", "O-O-O")
    move = re.sub(r"[!?+#]+$", "", move)

    return move


def normalize_color(value):
    value = str(value).strip().lower()

    if value in {"white", "w", "brancas", "branca", "1"}:
        return "white"

    if value in {"black", "b", "pretas", "preta", "0"}:
        return "black"

    return "unknown"


def normalize_result(value, color):
    result = str(value).strip().lower()

    if result in {"win", "victory", "won", "vitoria", "vitória"}:
        return "win"

    if result in {"draw", "drawn", "empate", "½-½"}:
        return "draw"

    if result in {"loss", "lost", "defeat", "derrota"}:
        return "loss"

    if result in {"1/2-1/2", "1/2", "0.5"}:
        return "draw"

    if result == "1-0":
        return "win" if color == "white" else "loss"

    if result == "0-1":
        return "win" if color == "black" else "loss"

    return "unknown"


@st.cache_data(show_spinner="Carregando partidas dos campeões...")
def load_data():
    all_players_file = DATA_DIR / "all_players.parquet"

    if all_players_file.exists():
        df = pd.read_parquet(all_players_file)
        df = normalize_columns(df)
    else:
        files = [
            file for file in DATA_DIR.glob("*.parquet")
            if file.name != "all_players.parquet"
        ]

        frames = []

        for file in files:
            player_df = normalize_columns(pd.read_parquet(file))

            if find_column(
                player_df, COLUMN_CANDIDATES["player"]
            ) is None:
                player_df["player"] = file.stem

            frames.append(player_df)

        if not frames:
            return pd.DataFrame()

        df = pd.concat(frames, ignore_index=True)

    columns = {
        field: find_column(df, candidates)
        for field, candidates in COLUMN_CANDIDATES.items()
    }

    if columns["player"] is None:
        raise ValueError(
            "Não foi encontrada a coluna que identifica o campeão. "
            f"Colunas disponíveis: {list(df.columns)}"
        )

    df["player_name"] = df[columns["player"]].astype(str).str.strip()

    if columns["white"]:
        df["white_name"] = df[columns["white"]].fillna("").astype(str)
    else:
        df["white_name"] = ""

    if columns["black"]:
        df["black_name"] = df[columns["black"]].fillna("").astype(str)
    else:
        df["black_name"] = ""

    if columns["opponent"]:
        df["opponent_name"] = (
            df[columns["opponent"]].fillna("").astype(str)
        )
    else:
        df["opponent_name"] = ""

    if columns["color"]:
        df["player_color"] = (
            df[columns["color"]].apply(normalize_color)
        )
    else:
        df["player_color"] = "unknown"

    unknown_color = df["player_color"] == "unknown"

    white_match = (
        df["player_name"].str.casefold()
        == df["white_name"].str.strip().str.casefold()
    )

    black_match = (
        df["player_name"].str.casefold()
        == df["black_name"].str.strip().str.casefold()
    )

    df.loc[unknown_color & white_match, "player_color"] = "white"
    df.loc[unknown_color & black_match, "player_color"] = "black"

    if columns["age"]:
        df["age"] = pd.to_numeric(
            df[columns["age"]], errors="coerce"
        )
    else:
        df["age"] = pd.NA

    if columns["date"]:
        df["date"] = pd.to_datetime(
            df[columns["date"]], errors="coerce"
        )
    else:
        df["date"] = pd.NaT

    if columns["precision"]:
        df["date_precision"] = (
            df[columns["precision"]]
            .fillna("unknown")
            .astype(str)
            .str.lower()
        )
    else:
        df["date_precision"] = "unknown"

    if columns["result"]:
        raw_results = df[columns["result"]]
    else:
        raw_results = pd.Series("unknown", index=df.index)

    df["player_result"] = [
        normalize_result(result, color)
        for result, color in zip(raw_results, df["player_color"])
    ]

    df["score"] = df["player_result"].map({
        "win": 1.0,
        "draw": 0.5,
        "loss": 0.0,
    })

    if columns["white_first"]:
        df["white_first"] = (
            df[columns["white_first"]].apply(normalize_move)
        )
    else:
        df["white_first"] = ""

    if columns["black_first"]:
        df["black_first"] = (
            df[columns["black_first"]].apply(normalize_move)
        )
    else:
        df["black_first"] = ""

    if columns["moves_san"]:
        san_moves = df[columns["moves_san"]].apply(parse_san_moves)

        for index, moves in san_moves.items():
            if moves:
                if not df.at[index, "white_first"]:
                    df.at[index, "white_first"] = normalize_move(moves[0])

                if len(moves) >= 2 and not df.at[index, "black_first"]:
                    df.at[index, "black_first"] = normalize_move(moves[1])

    df["white_first"] = df["white_first"].replace("", "unknown")
    df["black_first"] = df["black_first"].replace("", "unknown")

    df["age_group"] = (df["age"] // 5) * 5

    return df


def format_number(value):
    return f"{value:,.0f}".replace(",", ".")


def render_metrics(df):
    total = len(df)
    valid = df.dropna(subset=["score"])

    if valid.empty:
        win_rate = draw_rate = score = 0
    else:
        win_rate = (valid["player_result"] == "win").mean() * 100
        draw_rate = (valid["player_result"] == "draw").mean() * 100
        score = valid["score"].mean() * 100

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Partidas", format_number(total))
    c2.metric("Win Rate", f"{win_rate:.1f}%")
    c3.metric("Draw Rate", f"{draw_rate:.1f}%")
    c4.metric("Score", f"{score:.1f}%")


def get_categories(df, side, context=None):
    if side == "white":
        result = df[df["player_color"] == "white"].copy()

        result["category"] = result["white_first"].apply(
            lambda move: (
                WHITE_CATEGORIES[move]
                if move in WHITE_CATEGORIES
                else "Outros"
            )
        )

        return result, list(WHITE_CATEGORIES.values()) + ["Outros"]

    result = df[df["player_color"] == "black"].copy()

    result = result[
        result["white_first"] == context
    ].copy()

    categories = BLACK_CATEGORIES[context]

    result["category"] = result["black_first"].apply(
        lambda move: (
            categories[move]
            if move in categories
            else "Outros"
        )
    )

    return result, list(categories.values()) + ["Outros"]


def calculate_age_metrics(df, side, metric, context=None):
    categorized, categories = get_categories(df, side, context)

    categorized = categorized.dropna(subset=["age_group"]).copy()

    if categorized.empty:
        return pd.DataFrame(), categories

    total_by_age = (
        categorized.groupby("age_group")
        .size()
        .rename("total_games")
    )

    grouped = (
        categorized.groupby(["age_group", "category"])
        .agg(
            games=("category", "size"),
            wins=("player_result", lambda x: (x == "win").sum()),
            draws=("player_result", lambda x: (x == "draw").sum()),
            valid_results=("score", "count"),
        )
        .reset_index()
    )

    grouped["total_games"] = grouped["age_group"].map(total_by_age)

    if metric == "Popularidade":
        grouped["value"] = (
            grouped["games"] / grouped["total_games"] * 100
        )

    elif metric == "Win Rate":
        grouped["value"] = (
            grouped["wins"] / grouped["valid_results"].replace(0, pd.NA) * 100
        )

    else:
        grouped["value"] = (
            grouped["draws"] / grouped["valid_results"].replace(0, pd.NA) * 100
        )

    grouped["age_label"] = grouped["age_group"].apply(
        lambda age: f"{int(age)}–{int(age) + 4}"
    )

    return grouped, categories


def render_age_chart(df, side, metric, context=None):
    grouped, categories = calculate_age_metrics(
        df, side, metric, context
    )

    if grouped.empty:
        st.warning(
            "Não há partidas suficientes com idade e informações "
            "de abertura para gerar este gráfico."
        )
        return

    grouped = grouped.dropna(subset=["value"])

    if grouped.empty:
        st.warning("Não existem resultados válidos para esta métrica.")
        return

    fig = px.line(
        grouped,
        x="age_label",
        y="value",
        color="category",
        markers=True,
        category_orders={"category": categories},
        custom_data=["games"],
        labels={
            "age_label": "Idade do campeão",
            "value": f"{metric} (%)",
            "category": "Categoria",
        },
    )

    fig.update_traces(
        hovertemplate=(
            "Idade: %{x}<br>"
            "Categoria: %{fullData.name}<br>"
            f"{metric}: %{{y:.1f}}%<br>"
            "Partidas: %{customdata[0]}<extra></extra>"
        )
    )

    fig.update_layout(
        template="plotly_dark",
        height=520,
        hovermode="x unified",
        xaxis_title="Idade do campeão",
        yaxis_title=f"{metric} (%)",
        legend_title="Abertura",
    )

    fig.update_yaxes(range=[0, 100])

    st.plotly_chart(fig, use_container_width=True)

    st.caption(
        "Cada ponto representa uma faixa etária de cinco anos. "
        "A quantidade de partidas aparece ao passar o cursor sobre o gráfico."
    )

    table = grouped.pivot(
        index="age_label",
        columns="category",
        values="value",
    ).reset_index()

    st.dataframe(
        table,
        use_container_width=True,
        hide_index=True,
    )


def render_white_analysis(df, metric):
    st.subheader("Repertório de brancas")
    st.caption(
        "Considera exclusivamente partidas em que o campeão jogou de brancas."
    )

    white_df, categories = get_categories(df, "white")

    if white_df.empty:
        st.warning("Não foram encontradas partidas com o campeão de brancas.")
        return

    counts = (
        white_df["category"]
        .value_counts()
        .reindex(categories, fill_value=0)
        .rename_axis("Categoria")
        .reset_index(name="Partidas")
    )

    counts["Popularidade"] = (
        counts["Partidas"] / counts["Partidas"].sum() * 100
    )

    st.markdown("**Distribuição geral das primeiras jogadas**")

    fig = px.bar(
        counts,
        x="Categoria",
        y="Popularidade",
        text=counts["Popularidade"].map(lambda value: f"{value:.1f}%"),
        hover_data=["Partidas"],
        category_orders={"Categoria": categories},
        labels={"Popularidade": "Popularidade (%)"},
    )

    fig.update_layout(
        template="plotly_dark",
        height=350,
        showlegend=False,
    )

    st.plotly_chart(fig, use_container_width=True)

    st.divider()

    st.markdown("**Evolução por idade**")
    render_age_chart(df, "white", metric)


def render_black_analysis(df, metric):
    st.subheader("Repertório de pretas")
    st.caption(
        "Considera exclusivamente partidas em que o campeão jogou de pretas. "
        "As respostas são analisadas separadamente para cada primeira jogada "
        "do adversário."
    )

    context_label = st.selectbox(
        "Primeira jogada do adversário",
        options=["1.e4", "1.d4", "1.c4"],
        key="black_context",
    )

    context = {
        "1.e4": "e4",
        "1.d4": "d4",
        "1.c4": "c4",
    }[context_label]

    black_df, categories = get_categories(df, "black", context)

    if black_df.empty:
        st.warning(
            f"Não foram encontradas partidas em que o campeão jogou de "
            f"pretas contra {context_label}."
        )
        return

    counts = (
        black_df["category"]
        .value_counts()
        .reindex(categories, fill_value=0)
        .rename_axis("Categoria")
        .reset_index(name="Partidas")
    )

    counts["Popularidade"] = (
        counts["Partidas"] / counts["Partidas"].sum() * 100
    )

    st.markdown(
        f"**Distribuição das respostas contra {context_label}**"
    )

    fig = px.bar(
        counts,
        x="Categoria",
        y="Popularidade",
        text=counts["Popularidade"].map(lambda value: f"{value:.1f}%"),
        hover_data=["Partidas"],
        category_orders={"Categoria": categories},
        labels={"Popularidade": "Popularidade (%)"},
    )

    fig.update_layout(
        template="plotly_dark",
        height=350,
        showlegend=False,
    )

    st.plotly_chart(fig, use_container_width=True)

    st.divider()

    st.markdown("**Evolução por idade**")
    render_age_chart(df, "black", metric, context)


def render_comparison(df, metric):
    st.subheader("Comparação entre campeões")

    players = sorted(df["player_name"].dropna().unique())

    default_players = [
        player for player in ["Carlsen", "Kasparov", "Karpov"]
        if player in players
    ]

    selected_players = st.multiselect(
        "Campeões para comparar",
        options=players,
        default=default_players,
    )

    if not selected_players:
        st.info("Selecione pelo menos um campeão.")
        return

    side_label = st.radio(
        "Cor analisada",
        options=["Brancas", "Pretas"],
        horizontal=True,
        key="comparison_side",
    )

    side = "white" if side_label == "Brancas" else "black"

    context = None

    if side == "black":
        context_label = st.selectbox(
            "Primeira jogada do adversário",
            options=["1.e4", "1.d4", "1.c4"],
            key="comparison_black_context",
        )

        context = {
            "1.e4": "e4",
            "1.d4": "d4",
            "1.c4": "c4",
        }[context_label]

    frames = []

    for player in selected_players:
        player_df = df[
            df["player_name"].str.casefold() == player.casefold()
        ]

        grouped, _ = calculate_age_metrics(
            player_df, side, metric, context
        )

        if grouped.empty:
            continue

        grouped["player"] = player
        frames.append(grouped)

    if not frames:
        st.warning("Não há dados suficientes para comparar os campeões.")
        return

    comparison = pd.concat(frames, ignore_index=True)

    categories = (
        list(WHITE_CATEGORIES.values()) + ["Outros"]
        if side == "white"
        else list(BLACK_CATEGORIES[context].values()) + ["Outros"]
    )

    fig = px.line(
        comparison,
        x="age_label",
        y="value",
        color="player",
        line_dash="category",
        markers=True,
        category_orders={"category": categories},
        custom_data=["games", "category"],
        labels={
            "age_label": "Idade do campeão",
            "value": f"{metric} (%)",
            "player": "Campeão",
            "category": "Categoria",
        },
    )

    fig.update_traces(
        hovertemplate=(
            "Idade: %{x}<br>"
            "Campeão: %{fullData.name}<br>"
            "Categoria: %{customdata[1]}<br>"
            f"{metric}: %{{y:.1f}}%<br>"
            "Partidas: %{customdata[0]}<extra></extra>"
        )
    )

    fig.update_layout(
        template="plotly_dark",
        height=600,
        hovermode="x unified",
        yaxis_title=f"{metric} (%)",
        xaxis_title="Idade do campeão",
    )

    fig.update_yaxes(range=[0, 100])

    st.plotly_chart(fig, use_container_width=True)

    st.caption(
        "As linhas contínuas representam os campeões; os estilos de linha "
        "distinguem as categorias de abertura."
    )


def main():
    st.title("Análise de Jogadores")

    st.caption(
        "Repertório e desempenho dos 16 campeões mundiais, "
        "analisados por idade."
    )

    if not DATA_DIR.exists():
        st.error(f"Diretório não encontrado: {DATA_DIR}")
        st.stop()

    try:
        df = load_data()
    except Exception as error:
        st.error(f"Erro ao carregar os dados: {error}")
        st.stop()

    if df.empty:
        st.error("Nenhuma partida processada foi encontrada.")
        st.stop()

    players = sorted(df["player_name"].dropna().unique())

    st.sidebar.header("Filtros")

    selected_player = st.sidebar.selectbox(
        "Campeão principal",
        options=players,
        index=players.index("Carlsen") if "Carlsen" in players else 0,
    )

    player_df = df[
        df["player_name"].str.casefold() == selected_player.casefold()
    ].copy()

    valid_ages = player_df["age"].dropna()

    if not valid_ages.empty:
        min_age = int(valid_ages.min())
        max_age = int(valid_ages.max())

        if min_age < max_age:
            age_range = st.sidebar.slider(
                "Faixa etária",
                min_value=min_age,
                max_value=max_age,
                value=(min_age, max_age),
            )

            player_df = player_df[
                player_df["age"].between(age_range[0], age_range[1])
            ]

    precisions = sorted(
        player_df["date_precision"].dropna().unique()
    )

    selected_precisions = st.sidebar.multiselect(
        "Precisão das datas",
        options=precisions,
        default=precisions,
    )

    if selected_precisions:
        player_df = player_df[
            player_df["date_precision"].isin(selected_precisions)
        ]

    metric = st.sidebar.radio(
        "Métrica dos gráficos",
        options=["Popularidade", "Win Rate", "Draw Rate"],
        index=0,
    )

    st.sidebar.divider()

    st.sidebar.caption(
        f"Partidas do campeão: {format_number(len(player_df))}"
    )

    st.header(selected_player)

    render_metrics(player_df)

    st.divider()

    tabs = st.tabs([
        "Repertório de brancas",
        "Repertório de pretas",
        "Comparação",
        "Dados",
    ])

    with tabs[0]:
        render_white_analysis(player_df, metric)

    with tabs[1]:
        render_black_analysis(player_df, metric)

    with tabs[2]:
        render_comparison(df, metric)

    with tabs[3]:
        st.subheader("Dados do campeão")

        st.write(f"Campeão: **{selected_player}**")
        st.write(f"Partidas filtradas: **{format_number(len(player_df))}**")

        st.markdown("**Distribuição das cores**")

        color_counts = (
            player_df["player_color"]
            .value_counts()
            .rename_axis("Cor")
            .reset_index(name="Partidas")
        )

        st.dataframe(
            color_counts,
            use_container_width=True,
            hide_index=True,
        )

        st.markdown("**Precisão das datas**")

        precision_counts = (
            player_df["date_precision"]
            .value_counts()
            .rename_axis("Precisão")
            .reset_index(name="Partidas")
        )

        st.dataframe(
            precision_counts,
            use_container_width=True,
            hide_index=True,
        )

        st.markdown("**Resultados pela perspectiva do campeão**")

        result_counts = (
            player_df["player_result"]
            .value_counts()
            .rename_axis("Resultado")
            .reset_index(name="Partidas")
        )

        st.dataframe(
            result_counts,
            use_container_width=True,
            hide_index=True,
        )

        st.markdown("**Tabela completa**")

        st.dataframe(
            player_df,
            use_container_width=True,
            hide_index=True,
        )

        csv = player_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "Exportar dados filtrados (CSV)",
            data=csv,
            file_name=f"{selected_player.lower()}_analysis.csv",
            mime="text/csv",
        )

    st.divider()

    st.caption(
        "Chess Opening Observatory | Fonte: PGN Mentor | "
        "Categorias de abertura agrupadas para análise por idade."
    )


if __name__ == "__main__":
    main()