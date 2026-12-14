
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
        "player",
        "player_name",
        "champion",
        "champion_name",
        "world_champion",
    ],
    "white": ["white", "white_player"],
    "black": ["black", "black_player"],
    "color": [
        "color",
        "player_color",
        "champion_color",
        "side",
        "player_side",
    ],
    "date": ["date", "game_date"],
    "age": ["age", "player_age"],
    "precision": ["date_precision", "precision"],
    "result": [
        "player_result",
        "result_player",
        "champion_result",
        "result",
        "game_result",
    ],
    "white_first": [
        "first_move_white",
        "white_first_move",
        "white_first_move_san",
        "first_white_move",
        "white_first_san",
    ],
    "black_first": [
        "first_move_black",
        "black_first_move",
        "black_first_move_san",
        "first_black_move",
        "black_first_san",
    ],
    "moves_san": [
        "moves_san",
        "san_moves",
        "moves_algebraic",
        "san",
        "moves",
    ],
}

METRICS = [
    "Popularidade",
    "Win Rate",
    "Draw Rate",
]

METRIC_DESCRIPTIONS = {
    "Popularidade": (
        "Percentual de partidas em que o campeão utilizou "
        "a abertura selecionada."
    ),
    "Win Rate": (
        "Percentual de vitórias do campeão utilizando "
        "a abertura selecionada."
    ),
    "Draw Rate": (
        "Percentual de empates nas partidas utilizando "
        "a abertura selecionada."
    ),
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


def is_missing(value):
    if value is None:
        return True

    if isinstance(value, float) and pd.isna(value):
        return True

    return False


def normalize_move(value):
    if is_missing(value):
        return ""

    move = str(value).strip()

    if not move:
        return ""

    move = move.replace("0-0-0", "O-O-O")
    move = move.replace("0-0", "O-O")
    move = re.sub(r"[!?+#]+$", "", move)

    return move


def parse_san_moves(value):
    if is_missing(value):
        return []

    if isinstance(value, (list, tuple)):
        return [
            normalize_move(move)
            for move in value
            if normalize_move(move)
        ]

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

        token = normalize_move(token)

        if token:
            moves.append(token)

    return moves


def normalize_color(value):
    value = str(value).strip().lower()

    if value in {
        "white", "w", "brancas", "branca", "1"
    }:
        return "white"

    if value in {
        "black", "b", "pretas", "preta", "0"
    }:
        return "black"

    return "unknown"


def normalize_result(value, color):
    result = str(value).strip().lower()

    if result in {
        "win", "victory", "won", "vitoria", "vitória"
    }:
        return "win"

    if result in {
        "draw", "drawn", "empate", "½-½", "1/2-1/2"
    }:
        return "draw"

    if result in {
        "loss", "lost", "defeat", "derrota"
    }:
        return "loss"

    if result == "1-0":
        return "win" if color == "white" else "loss"

    if result == "0-1":
        return "win" if color == "black" else "loss"

    return "unknown"


@st.cache_data(show_spinner="Carregando partidas dos campeões...")
def load_data():
    all_players_file = DATA_DIR / "all_players.parquet"

    if all_players_file.exists():
        df = normalize_columns(
            pd.read_parquet(all_players_file)
        )
    else:
        files = [
            file
            for file in DATA_DIR.glob("*.parquet")
            if file.name != "all_players.parquet"
        ]

        frames = []

        for file in files:
            player_df = normalize_columns(
                pd.read_parquet(file)
            )

            if find_column(
                player_df,
                COLUMN_CANDIDATES["player"],
            ) is None:
                player_df["player"] = file.stem

            frames.append(player_df)

        if not frames:
            return pd.DataFrame()

        df = pd.concat(
            frames,
            ignore_index=True,
        )

    columns = {
        field: find_column(df, candidates)
        for field, candidates in COLUMN_CANDIDATES.items()
    }

    if columns["player"] is None:
        raise ValueError(
            "Não foi encontrada a coluna que identifica o campeão. "
            f"Colunas disponíveis: {list(df.columns)}"
        )

    df["player_name"] = (
        df[columns["player"]]
        .astype(str)
        .str.strip()
    )

    if columns["color"]:
        df["player_color"] = (
            df[columns["color"]]
            .apply(normalize_color)
        )
    else:
        df["player_color"] = "unknown"

    if columns["white"] and columns["black"]:
        white_names = (
            df[columns["white"]]
            .fillna("")
            .astype(str)
            .str.strip()
        )

        black_names = (
            df[columns["black"]]
            .fillna("")
            .astype(str)
            .str.strip()
        )

        white_match = (
            df["player_name"].str.casefold()
            == white_names.str.casefold()
        )

        black_match = (
            df["player_name"].str.casefold()
            == black_names.str.casefold()
        )

        unknown = df["player_color"] == "unknown"

        df.loc[
            unknown & white_match,
            "player_color",
        ] = "white"

        df.loc[
            unknown & black_match,
            "player_color",
        ] = "black"

    if columns["age"]:
        df["age"] = pd.to_numeric(
            df[columns["age"]],
            errors="coerce",
        )
    else:
        df["age"] = pd.NA

    df["age_year"] = df["age"].apply(
        lambda value: (
            int(value)
            if pd.notna(value)
            else pd.NA
        )
    )

    if columns["date"]:
        df["date"] = pd.to_datetime(
            df[columns["date"]],
            errors="coerce",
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
        raw_results = pd.Series(
            "unknown",
            index=df.index,
        )

    df["player_result"] = [
        normalize_result(result, color)
        for result, color in zip(
            raw_results,
            df["player_color"],
        )
    ]

    df["score"] = df["player_result"].map({
        "win": 1.0,
        "draw": 0.5,
        "loss": 0.0,
    })

    if columns["white_first"]:
        df["white_first"] = (
            df[columns["white_first"]]
            .apply(normalize_move)
        )
    else:
        df["white_first"] = ""

    if columns["black_first"]:
        df["black_first"] = (
            df[columns["black_first"]]
            .apply(normalize_move)
        )
    else:
        df["black_first"] = ""

    if columns["moves_san"]:
        san_moves = df[columns["moves_san"]].apply(
            parse_san_moves
        )

        for index, moves in san_moves.items():
            if not moves:
                continue

            if not df.at[index, "white_first"]:
                df.at[index, "white_first"] = moves[0]

            if (
                len(moves) >= 2
                and not df.at[index, "black_first"]
            ):
                df.at[index, "black_first"] = moves[1]

    df["white_first"] = (
        df["white_first"].replace("", "unknown")
    )

    df["black_first"] = (
        df["black_first"].replace("", "unknown")
    )

    return df


def format_number(value):
    return f"{value:,.0f}".replace(",", ".")


def render_metrics(df):
    total = len(df)
    valid = df.dropna(subset=["score"])

    if valid.empty:
        win_rate = 0
        draw_rate = 0
        score = 0
    else:
        win_rate = (
            (valid["player_result"] == "win").mean()
            * 100
        )

        draw_rate = (
            (valid["player_result"] == "draw").mean()
            * 100
        )

        score = valid["score"].mean() * 100

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Partidas analisadas",
        format_number(total),
    )

    col2.metric(
        "Win Rate",
        f"{win_rate:.1f}%",
    )

    col3.metric(
        "Draw Rate",
        f"{draw_rate:.1f}%",
    )

    col4.metric(
        "Score",
        f"{score:.1f}%",
    )


def prepare_side_data(df, side, context=None):
    if side == "white":
        result = df[
            df["player_color"] == "white"
        ].copy()

        result["category"] = result["white_first"].apply(
            lambda move: (
                WHITE_CATEGORIES[move]
                if move in WHITE_CATEGORIES
                else "Outros"
            )
        )

        return result

    result = df[
        df["player_color"] == "black"
    ].copy()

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

    return result


def calculate_age_metrics(
    df,
    side,
    metric,
    context=None,
):
    categorized = prepare_side_data(
        df,
        side,
        context,
    )

    categorized = categorized.dropna(
        subset=["age_year"]
    ).copy()

    if categorized.empty:
        return pd.DataFrame()

    categorized["age_year"] = (
        categorized["age_year"].astype(int)
    )

    grouped = (
        categorized.groupby(
            ["age_year", "category"]
        )
        .agg(
            games=("category", "size"),
            wins=(
                "player_result",
                lambda values: (values == "win").sum(),
            ),
            draws=(
                "player_result",
                lambda values: (values == "draw").sum(),
            ),
            valid_results=("score", "count"),
        )
        .reset_index()
    )

    totals = (
        categorized.groupby("age_year")
        .size()
        .rename("total_games")
    )

    grouped["total_games"] = (
        grouped["age_year"].map(totals)
    )

    if metric == "Popularidade":
        grouped["value"] = (
            grouped["games"]
            / grouped["total_games"]
            * 100
        )

    elif metric == "Win Rate":
        grouped["value"] = (
            grouped["wins"]
            / grouped["valid_results"].replace(0, pd.NA)
            * 100
        )

    else:
        grouped["value"] = (
            grouped["draws"]
            / grouped["valid_results"].replace(0, pd.NA)
            * 100
        )

    return grouped


def render_age_chart(
    df,
    side,
    metric,
    context=None,
    selected_categories=None,
):
    grouped = calculate_age_metrics(
        df,
        side,
        metric,
        context,
    )

    if grouped.empty:
        st.warning(
            "Não existem partidas suficientes com idade "
            "e informações de abertura."
        )
        return

    if selected_categories:
        grouped = grouped[
            grouped["category"].isin(selected_categories)
        ].copy()

    grouped = grouped.dropna(
        subset=["value"]
    )

    if grouped.empty:
        st.warning(
            "Não existem resultados válidos para essa seleção."
        )
        return

    if side == "white":
        category_order = (
            list(WHITE_CATEGORIES.values())
            + ["Outros"]
        )
    else:
        category_order = (
            list(BLACK_CATEGORIES[context].values())
            + ["Outros"]
        )

    fig = px.line(
        grouped,
        x="age_year",
        y="value",
        color="category",
        markers=True,
        category_orders={
            "category": category_order
        },
        custom_data=[
            "games",
            "total_games",
        ],
        labels={
            "age_year": "Idade",
            "value": f"{metric} (%)",
            "category": "Abertura",
        },
    )

    fig.update_traces(
        hovertemplate=(
            "Idade: %{x} anos<br>"
            "Abertura: %{fullData.name}<br>"
            f"{metric}: %{{y:.1f}}%<br>"
            "Partidas na abertura: %{customdata[0]}<br>"
            "Partidas no período: %{customdata[1]}"
            "<extra></extra>"
        )
    )

    fig.update_layout(
        template="plotly_dark",
        height=500,
        hovermode="x unified",
        xaxis_title="Idade do campeão",
        yaxis_title=f"{metric} (%)",
        legend_title="Abertura",
        margin=dict(
            l=20,
            r=20,
            t=35,
            b=20,
        ),
    )

    fig.update_xaxes(
        dtick=1,
        tickformat="d",
    )

    fig.update_yaxes(
        range=[0, 100]
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
    )

    st.caption(
        "Cada ponto representa um ano completo de idade. "
        "Passe o cursor sobre os pontos para consultar "
        "a quantidade de partidas."
    )


def render_distribution(
    df,
    side,
    context=None,
):
    categorized = prepare_side_data(
        df,
        side,
        context,
    )

    if categorized.empty:
        st.warning(
            "Não foram encontradas partidas para essa análise."
        )
        return

    if side == "white":
        categories = (
            list(WHITE_CATEGORIES.values())
            + ["Outros"]
        )
    else:
        categories = (
            list(BLACK_CATEGORIES[context].values())
            + ["Outros"]
        )

    counts = (
        categorized["category"]
        .value_counts()
        .reindex(categories, fill_value=0)
        .rename_axis("Categoria")
        .reset_index(name="Partidas")
    )

    total = counts["Partidas"].sum()

    counts["Popularidade"] = (
        counts["Partidas"] / total * 100
        if total
        else 0
    )

    fig = px.bar(
        counts,
        x="Categoria",
        y="Popularidade",
        text=counts["Popularidade"].map(
            lambda value: f"{value:.1f}%"
        ),
        hover_data=["Partidas"],
        category_orders={
            "Categoria": categories
        },
        labels={
            "Popularidade": "Popularidade (%)",
        },
    )

    fig.update_layout(
        template="plotly_dark",
        height=320,
        showlegend=False,
        margin=dict(
            l=20,
            r=20,
            t=25,
            b=20,
        ),
    )

    fig.update_traces(
        textposition="outside"
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
    )


def render_white_analysis(df, metric):
    st.subheader("Repertório de brancas")

    st.caption(
        "Análise exclusiva das partidas em que o campeão "
        "jogou com as peças brancas."
    )

    total_white = len(
        df[df["player_color"] == "white"]
    )

    st.metric(
        "Partidas de brancas",
        format_number(total_white),
    )

    st.markdown("#### Distribuição das primeiras jogadas")

    render_distribution(
        df,
        "white",
    )

    st.divider()

    st.markdown("#### Evolução do repertório por idade")

    st.caption(
        f"Métrica selecionada: **{metric}**. "
        f"{METRIC_DESCRIPTIONS[metric]}"
    )

    render_age_chart(
        df,
        "white",
        metric,
    )


def render_black_analysis(df, metric):
    st.subheader("Repertório de pretas")

    st.caption(
        "Análise exclusiva das partidas em que o campeão "
        "jogou com as peças pretas."
    )

    total_black = len(
        df[df["player_color"] == "black"]
    )

    st.metric(
        "Partidas de pretas",
        format_number(total_black),
    )

    st.markdown("#### Escolha a abertura do adversário")

    context_label = st.radio(
        "O que o adversário jogou?",
        options=["1.e4", "1.d4", "1.c4"],
        horizontal=True,
        key="individual_black_context",
    )

    context = {
        "1.e4": "e4",
        "1.d4": "d4",
        "1.c4": "c4",
    }[context_label]

    black_df = prepare_side_data(
        df,
        "black",
        context,
    )

    if black_df.empty:
        st.warning(
            f"Não foram encontradas partidas de pretas "
            f"contra {context_label}."
        )
        return

    st.markdown(
        f"#### Respostas contra {context_label}"
    )

    render_distribution(
        df,
        "black",
        context,
    )

    st.divider()

    st.markdown(
        f"#### Evolução das respostas contra {context_label}"
    )

    st.caption(
        f"Métrica selecionada: **{metric}**. "
        f"{METRIC_DESCRIPTIONS[metric]}"
    )

    render_age_chart(
        df,
        "black",
        metric,
        context,
    )


def render_individual_analysis(
    df,
    players,
    metric,
    age_range,
    selected_precisions,
):
    st.subheader("Análise individual")

    col1, col2 = st.columns(
        [2, 1],
        vertical_alignment="center",
    )

    with col1:
        selected_player = st.selectbox(
            "Escolha o campeão",
            options=players,
            index=(
                players.index("Carlsen")
                if "Carlsen" in players
                else 0
            ),
            key="individual_player",
        )

    with col2:
        st.metric(
            "Campeões disponíveis",
            len(players),
        )

    player_df = df[
        df["player_name"].str.casefold()
        == selected_player.casefold()
    ].copy()

    if age_range:
        player_df = player_df[
            player_df["age_year"].between(
                age_range[0],
                age_range[1],
            )
        ]

    if selected_precisions:
        player_df = player_df[
            player_df["date_precision"].isin(
                selected_precisions
            )
        ]

    st.divider()

    st.markdown(f"## {selected_player}")

    render_metrics(player_df)

    st.divider()

    white_tab, black_tab, data_tab = st.tabs([
        "♔ De brancas",
        "♚ De pretas",
        "Dados",
    ])

    with white_tab:
        render_white_analysis(
            player_df,
            metric,
        )

    with black_tab:
        render_black_analysis(
            player_df,
            metric,
        )

    with data_tab:
        st.subheader("Dados das partidas")

        st.caption(
            "Partidas do campeão após aplicação dos filtros."
        )

        precision_counts = (
            player_df["date_precision"]
            .value_counts()
            .rename_axis("Precisão")
            .reset_index(name="Partidas")
        )

        result_counts = (
            player_df["player_result"]
            .value_counts()
            .rename_axis("Resultado")
            .reset_index(name="Partidas")
        )

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Precisão das datas**")
            st.dataframe(
                precision_counts,
                use_container_width=True,
                hide_index=True,
            )

        with col2:
            st.markdown("**Resultados**")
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

        csv = player_df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "Exportar partidas em CSV",
            data=csv,
            file_name=(
                f"{selected_player.lower()}_analysis.csv"
            ),
            mime="text/csv",
        )


def render_comparison_analysis(
    df,
    players,
    metric,
    age_range,
    selected_precisions,
):
    st.subheader("Comparação entre campeões")

    st.caption(
        "Compare o repertório de diferentes campeões "
        "na mesma abertura e ao longo da idade."
    )

    st.markdown("#### 1. Escolha os campeões")

    default_players = [
        player
        for player in [
            "Carlsen",
            "Kasparov",
            "Karpov",
        ]
        if player in players
    ]

    selected_players = st.multiselect(
        "Campeões que deseja comparar",
        options=players,
        default=default_players,
        key="comparison_players",
        placeholder="Selecione um ou mais campeões",
    )

    if not selected_players:
        st.info(
            "Selecione pelo menos um campeão para começar."
        )
        return

    st.markdown("#### 2. Escolha o lado do tabuleiro")

    side_label = st.radio(
        "Qual repertório deseja comparar?",
        options=[
            "Brancas",
            "Pretas",
        ],
        horizontal=True,
        key="comparison_side",
    )

    side = (
        "white"
        if side_label == "Brancas"
        else "black"
    )

    context = None
    context_label = None

    if side == "white":
        st.markdown("#### 3. Escolha a primeira jogada")

        selected_category = st.radio(
            "Abertura de brancas",
            options=list(
                WHITE_CATEGORIES.values()
            ),
            horizontal=True,
            key="comparison_white_category",
        )

    else:
        st.markdown("#### 3. Escolha a abertura do adversário")

        context_label = st.radio(
            "Primeira jogada do adversário",
            options=[
                "1.e4",
                "1.d4",
                "1.c4",
            ],
            horizontal=True,
            key="comparison_black_context",
        )

        context = {
            "1.e4": "e4",
            "1.d4": "d4",
            "1.c4": "c4",
        }[context_label]

        st.markdown("#### 4. Escolha a resposta")

        selected_category = st.radio(
            "Resposta de pretas",
            options=list(
                BLACK_CATEGORIES[context].values()
            ),
            horizontal=True,
            key="comparison_black_category",
        )

    st.divider()

    st.markdown("#### Resultado da comparação")

    if side == "white":
        description = (
            f"Comparação da frequência de **{selected_category}** "
            "entre os campeões selecionados."
        )
    else:
        description = (
            f"Comparação da resposta **{selected_category}** "
            f"contra **{context_label}**."
        )

    st.markdown(description)

    st.caption(
        f"Métrica: **{metric}**. "
        f"{METRIC_DESCRIPTIONS[metric]}"
    )

    frames = []

    for player in selected_players:
        player_df = df[
            df["player_name"].str.casefold()
            == player.casefold()
        ].copy()

        if age_range:
            player_df = player_df[
                player_df["age_year"].between(
                    age_range[0],
                    age_range[1],
                )
            ]

        if selected_precisions:
            player_df = player_df[
                player_df["date_precision"].isin(
                    selected_precisions
                )
            ]

        grouped = calculate_age_metrics(
            player_df,
            side,
            metric,
            context,
        )

        if grouped.empty:
            continue

        selected_data = grouped[
            grouped["category"] == selected_category
        ].copy()

        if selected_data.empty:
            continue

        selected_data["player"] = player

        frames.append(selected_data)

    if not frames:
        st.warning(
            "Não existem dados suficientes para essa combinação."
        )
        return

    comparison = pd.concat(
        frames,
        ignore_index=True,
    )

    fig = px.line(
        comparison,
        x="age_year",
        y="value",
        color="player",
        markers=True,
        custom_data=[
            "games",
            "total_games",
        ],
        labels={
            "age_year": "Idade",
            "value": f"{metric} (%)",
            "player": "Campeão",
        },
    )

    fig.update_traces(
        hovertemplate=(
            "Idade: %{x} anos<br>"
            "Campeão: %{fullData.name}<br>"
            f"{metric}: %{{y:.1f}}%<br>"
            "Partidas na abertura: %{customdata[0]}<br>"
            "Partidas no período: %{customdata[1]}"
            "<extra></extra>"
        )
    )

    fig.update_layout(
        template="plotly_dark",
        height=550,
        hovermode="x unified",
        xaxis_title="Idade do campeão",
        yaxis_title=f"{metric} (%)",
        legend_title="Campeão",
        margin=dict(
            l=20,
            r=20,
            t=35,
            b=20,
        ),
    )

    fig.update_xaxes(
        dtick=1,
        tickformat="d",
    )

    fig.update_yaxes(
        range=[0, 100]
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
    )

    st.caption(
        "Cada linha representa um campeão. "
        "Cada ponto representa um ano completo de idade."
    )

    st.markdown("#### Dados detalhados")

    table = comparison.pivot(
        index="age_year",
        columns="player",
        values="value",
    ).reset_index()

    table = table.rename(
        columns={"age_year": "Idade"}
    )

    st.dataframe(
        table,
        use_container_width=True,
        hide_index=True,
    )


def main():
    st.title("Análise de Jogadores")

    st.caption(
        "Explore os repertórios, resultados e evolução "
        "dos 16 campeões mundiais de xadrez."
    )

    if not DATA_DIR.exists():
        st.error(
            f"Diretório de dados não encontrado: {DATA_DIR}"
        )
        st.stop()

    try:
        df = load_data()
    except Exception as error:
        st.error(
            f"Erro ao carregar os dados: {error}"
        )
        st.stop()

    if df.empty:
        st.error(
            "Nenhuma partida processada foi encontrada."
        )
        st.stop()

    players = sorted(
        df["player_name"]
        .dropna()
        .unique()
    )

    st.divider()

    st.markdown("### Como deseja analisar os jogadores?")

    mode = st.radio(
        "Modo de análise",
        options=[
            "Análise individual",
            "Comparar campeões",
        ],
        horizontal=True,
        key="analysis_mode",
        label_visibility="collapsed",
    )

    st.divider()

    st.markdown("### Configurações da análise")

    col1, col2 = st.columns(
        [1, 1],
        gap="large",
    )

    with col1:
        metric = st.selectbox(
            "Métrica",
            options=METRICS,
            index=0,
            key="global_metric",
        )

        st.caption(
            METRIC_DESCRIPTIONS[metric]
        )

    with col2:
        precisions = sorted(
            df["date_precision"]
            .dropna()
            .unique()
        )

        selected_precisions = st.multiselect(
            "Precisão das datas",
            options=precisions,
            default=precisions,
            key="global_precisions",
            help=(
                "Datas anuais e mensais são aproximadas. "
                "Datas diárias são exatas."
            ),
        )

    valid_ages = df["age_year"].dropna()

    age_range = None

    if not valid_ages.empty:
        min_age = int(valid_ages.min())
        max_age = int(valid_ages.max())

        if min_age < max_age:
            age_range = st.slider(
                "Faixa etária analisada",
                min_value=min_age,
                max_value=max_age,
                value=(min_age, max_age),
                step=1,
                help=(
                    "Define quais idades serão exibidas "
                    "nos gráficos e nas estatísticas."
                ),
            )

    st.divider()

    if mode == "Análise individual":
        render_individual_analysis(
            df,
            players,
            metric,
            age_range,
            selected_precisions,
        )

    else:
        render_comparison_analysis(
            df,
            players,
            metric,
            age_range,
            selected_precisions,
        )

    st.divider()

    st.caption(
        "Chess Opening Observatory | "
        "Fonte: PGN Mentor | "
        "Análise de 16 campeões mundiais."
    )


if __name__ == "__main__":
    main()
