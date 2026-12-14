import html
from pathlib import Path
import re

import pandas as pd
import plotly.express as px
import streamlit as st


ROOT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT_DIR / "data" / "players" / "processed"

INK = "#E8EDF7"
SLATE = "#65B5FF"
MUTED = "#91A3BC"
GRID = "rgba(143, 163, 190, 0.14)"
AXIS_LINE = "rgba(143, 163, 190, 0.28)"
FONT_STACK = "DM Sans, Arial, sans-serif"

PLOT_CONFIG = {
    "displaylogo": False,
    "responsive": True,
    "modeBarButtonsToRemove": ["lasso2d", "select2d"],
}

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');
:root { color-scheme: dark; }
.stApp { background:#080D17; color:#EAF1FB; font-family:'DM Sans',sans-serif; }
#MainMenu, footer { visibility:hidden; }
header[data-testid="stHeader"] { background:rgba(8,13,23,.94); border-bottom:1px solid #1E3148; }
[data-testid="stSidebarCollapsedControl"] { display:none; }
.block-container { max-width:1780px; padding:1.1rem 1.7rem 2rem; }
h1,h2,h3,[data-testid="stMetricValue"] { font-family:'Space Grotesk',sans-serif; }
.app-heading { display:flex; align-items:center; justify-content:space-between; gap:1rem; margin:.15rem 0 .9rem; }
.app-kicker { color:#68B8FF; font-size:.72rem; font-weight:700; letter-spacing:.16em; text-transform:uppercase; }
.app-heading h1 { color:#F1F6FD; font-size:clamp(1.35rem,2.3vw,2rem); margin:.18rem 0 0; letter-spacing:-.04em; }
.app-period { color:#8FA4C0; font-size:.8rem; white-space:nowrap; }
.filter-heading { color:#78C3FF; font-family:'Space Grotesk',sans-serif; font-size:.78rem; font-weight:700; letter-spacing:.12em; margin:.1rem 0 .85rem; }
.filter-divider { border-top:1px solid #293D56; margin:.85rem 0 .65rem; }
.filter-note { color:#8FA4BF; font-size:.72rem; line-height:1.5; margin:.65rem .1rem .2rem; }
[data-baseweb="select"] > div, [data-baseweb="input"] > div { background:#111E30; border-color:#314762; color:#EAF1FB; }
[data-baseweb="popover"] { background:#142238; border:1px solid #36516F; }
[data-baseweb="menu"] { background:#142238; }
[role="option"] { background:#142238; color:#EAF1FB; }
[role="option"]:hover, [aria-selected="true"][role="option"] { background:#24466B !important; color:#FFFFFF !important; }
[data-baseweb="tag"] { background:#1C4268 !important; color:#EAF5FF !important; }
div[data-testid="stVerticalBlockBorderWrapper"] { background:#101B2B; border:1px solid #263B55; border-radius:16px; padding:.6rem .8rem .35rem; }
div[data-testid="stPlotlyChart"] { background:#0E1827; border:1px solid #263B55; border-radius:16px; padding:5px 5px 0; }
.kpi-grid { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:12px; margin:.4rem 0 .85rem; }
.kpi { background:#101B2B; border:1px solid #263B55; border-radius:13px; padding:11px 14px; min-width:0; }
.kpi-label { color:#91A8C4; font-size:.72rem; font-weight:700; letter-spacing:.06em; text-transform:uppercase; }
.kpi-value { color:#F0F6FF; font-family:'Space Grotesk',sans-serif; font-size:1.25rem; font-weight:700; line-height:1.25; margin:.25rem 0; }
.kpi-detail { color:#91A4BD; font-size:.76rem; line-height:1.4; }
.panel-title { color:#EAF2FC; font-family:'Space Grotesk',sans-serif; font-size:1.08rem; font-weight:700; margin:.15rem 0 .2rem; }
.panel-description { color:#91A4BD; font-size:.82rem; line-height:1.5; margin-bottom:.55rem; }
div[data-testid="stTabs"] { margin-top:.35rem; }
div[data-testid="stTabs"] button[role="tab"] { color:#8FA4BF; font-weight:600; font-size:.86rem; padding:.55rem .85rem; }
div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] { color:#79C3FF; border-bottom-color:#65B5FF; }
div[data-testid="stDataFrame"] { border:1px solid #263B55; border-radius:12px; overflow:hidden; }
.stButton button, div[data-testid="stDownloadButton"] button { border-radius:9px; border:1px solid #314B68; background:#172A40; color:#E4F0FF; font-weight:600; min-height:2.25rem; }
.stButton button:hover, div[data-testid="stDownloadButton"] button:hover { border-color:#78C2FF; color:#FFFFFF; background:#24486D; }
.stRadio label, .stCheckbox label { color:#DDE9F7 !important; }
hr { border-color:#263B55; }
@media(max-width:1050px) { .kpi-grid { grid-template-columns:repeat(2,minmax(0,1fr)); } }
</style>
    """,
    unsafe_allow_html=True,
)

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
    "player": ["player", "player_name", "champion", "champion_name", "world_champion"],
    "white": ["white", "white_player"],
    "black": ["black", "black_player"],
    "color": ["color", "player_color", "champion_color", "side", "player_side"],
    "date": ["date", "game_date"],
    "age": ["age", "player_age"],
    "precision": ["date_precision", "precision"],
    "result": ["player_result", "result_player", "champion_result", "result", "game_result"],
    "white_first": ["first_move_white", "white_first_move", "white_first_move_san", "first_white_move", "white_first_san"],
    "black_first": ["first_move_black", "black_first_move", "black_first_move_san", "first_black_move", "black_first_san"],
    "moves_san": ["moves_san", "san_moves", "moves_algebraic", "san", "moves"],
}

METRICS = [
    "Popularidade",
    "Win Rate",
    "Draw Rate",
]

METRIC_DESCRIPTIONS = {
    "Popularidade": "Percentual de partidas em que o campeão utilizou a abertura selecionada.",
    "Win Rate": "Percentual de vitórias do campeão utilizando a abertura selecionada.",
    "Draw Rate": "Percentual de empates nas partidas utilizando a abertura selecionada.",
}


def esc(value):
    return html.escape(str(value))


def find_column(df, candidates):
    for column in candidates:
        if column in df.columns:
            return column
    return None


def normalize_columns(df):
    df.columns = [str(column).strip().lower().replace(" ", "_") for column in df.columns]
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
    move = move.replace("0-0-0", "O-O-O").replace("0-0", "O-O")
    return re.sub(r"[!?+#]+$", "", move)


def parse_san_moves(value):
    if is_missing(value):
        return []
    if isinstance(value, (list, tuple)):
        return [normalize_move(move) for move in value if normalize_move(move)]
    text = str(value).strip()
    if not text:
        return []
    tokens = text.split()
    moves = []
    for token in tokens:
        token = token.strip()
        if not token or re.fullmatch(r"\d+\.(\.\.)?", token):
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
    if value in {"white", "w", "brancas", "branca", "1"}:
        return "white"
    if value in {"black", "b", "pretas", "preta", "0"}:
        return "black"
    return "unknown"


def normalize_result(value, color):
    result = str(value).strip().lower()
    if result in {"win", "victory", "won", "vitoria", "vitória"}:
        return "win"
    if result in {"draw", "drawn", "empate", "½-½", "1/2-1/2"}:
        return "draw"
    if result in {"loss", "lost", "defeat", "derrota"}:
        return "loss"
    if result == "1-0":
        return "win" if color == "white" else "loss"
    if result == "0-1":
        return "win" if color == "black" else "loss"
    return "unknown"


def base_layout(height):
    return dict(
        template="plotly_dark",
        height=height,
        separators=",.",
        margin=dict(l=32, r=18, t=30, b=36),
        plot_bgcolor="#101927",
        paper_bgcolor="#101927",
        font=dict(family=FONT_STACK, size=12, color=INK),
        hoverlabel=dict(
            bgcolor="#172A40",
            bordercolor="#65B5FF",
            font=dict(family=FONT_STACK, size=12, color="#F4F8FF"),
        ),
    )


@st.cache_data(show_spinner="Carregando partidas dos campeões...")
def load_data():
    all_players_file = DATA_DIR / "all_players.parquet"
    if all_players_file.exists():
        df = normalize_columns(pd.read_parquet(all_players_file))
    else:
        files = [
            file for file in DATA_DIR.glob("*.parquet") if file.name != "all_players.parquet"
        ]
        frames = []
        for file in files:
            player_df = normalize_columns(pd.read_parquet(file))
            if find_column(player_df, COLUMN_CANDIDATES["player"]) is None:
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
    df["player_color"] = (
        df[columns["color"]].apply(normalize_color) if columns["color"] else "unknown"
    )

    if columns["white"] and columns["black"]:
        white_names = df[columns["white"]].fillna("").astype(str).str.strip()
        black_names = df[columns["black"]].fillna("").astype(str).str.strip()
        white_match = df["player_name"].str.casefold() == white_names.str.casefold()
        black_match = df["player_name"].str.casefold() == black_names.str.casefold()
        unknown = df["player_color"] == "unknown"
        df.loc[unknown & white_match, "player_color"] = "white"
        df.loc[unknown & black_match, "player_color"] = "black"

    df["age"] = (
        pd.to_numeric(df[columns["age"]], errors="coerce") if columns["age"] else pd.NA
    )
    df["age_year"] = df["age"].apply(lambda value: int(value) if pd.notna(value) else pd.NA)
    df["date"] = (
        pd.to_datetime(df[columns["date"]], errors="coerce") if columns["date"] else pd.NaT
    )
    df["date_precision"] = (
        df[columns["precision"]].fillna("unknown").astype(str).str.lower()
        if columns["precision"]
        else "unknown"
    )

    raw_results = (
        df[columns["result"]] if columns["result"] else pd.Series("unknown", index=df.index)
    )
    df["player_result"] = [
        normalize_result(result, color)
        for result, color in zip(raw_results, df["player_color"])
    ]
    df["score"] = df["player_result"].map({"win": 1.0, "draw": 0.5, "loss": 0.0})

    df["white_first"] = (
        df[columns["white_first"]].apply(normalize_move) if columns["white_first"] else ""
    )
    df["black_first"] = (
        df[columns["black_first"]].apply(normalize_move) if columns["black_first"] else ""
    )

    if columns["moves_san"]:
        san_moves = df[columns["moves_san"]].apply(parse_san_moves)
        for index, moves in san_moves.items():
            if not moves:
                continue
            if not df.at[index, "white_first"]:
                df.at[index, "white_first"] = moves[0]
            if len(moves) >= 2 and not df.at[index, "black_first"]:
                df.at[index, "black_first"] = moves[1]

    df["white_first"] = df["white_first"].replace("", "unknown")
    df["black_first"] = df["black_first"].replace("", "unknown")
    return df


def format_number(value):
    return f"{value:,.0f}".replace(",", ".")


def kpi_card(label, value, detail):
    return (
        '<div class="kpi">'
        f'<div class="kpi-label">{esc(label)}</div>'
        f'<div class="kpi-value">{esc(value)}</div>'
        f'<div class="kpi-detail">{esc(detail)}</div>'
        "</div>"
    )


def render_metrics(df):
    total = len(df)
    valid = df.dropna(subset=["score"])
    if valid.empty:
        win_rate = draw_rate = score = 0.0
    else:
        win_rate = (valid["player_result"] == "win").mean() * 100
        draw_rate = (valid["player_result"] == "draw").mean() * 100
        score = valid["score"].mean() * 100

    white_count = int((df["player_color"] == "white").sum())
    black_count = int((df["player_color"] == "black").sum())

    html_cards = "".join(
        [
            kpi_card(
                "Partidas analisadas",
                format_number(total),
                f"{format_number(white_count)} brancas · {format_number(black_count)} pretas",
            ),
            kpi_card("Win Rate", f"{win_rate:.1f}%", "Vitórias no recorte"),
            kpi_card("Draw Rate", f"{draw_rate:.1f}%", "Empates no recorte"),
            kpi_card("Score médio", f"{score:.1f}%", "1 pt vitória · 0,5 empate"),
        ]
    )
    st.markdown(f'<div class="kpi-grid">{html_cards}</div>', unsafe_allow_html=True)


def prepare_side_data(df, side, context=None):
    if side == "white":
        result = df[df["player_color"] == "white"].copy()
        result["category"] = result["white_first"].apply(
            lambda move: WHITE_CATEGORIES[move] if move in WHITE_CATEGORIES else "Outros"
        )
        return result

    result = df[(df["player_color"] == "black") & (df["white_first"] == context)].copy()
    categories = BLACK_CATEGORIES[context]
    result["category"] = result["black_first"].apply(
        lambda move: categories[move] if move in categories else "Outros"
    )
    return result


def calculate_age_metrics(df, side, metric, context=None):
    categorized = prepare_side_data(df, side, context)
    categorized = categorized.dropna(subset=["age_year"]).copy()
    if categorized.empty:
        return pd.DataFrame()

    categorized["age_year"] = categorized["age_year"].astype(int)
    grouped = (
        categorized.groupby(["age_year", "category"])
        .agg(
            games=("category", "size"),
            wins=("player_result", lambda values: (values == "win").sum()),
            draws=("player_result", lambda values: (values == "draw").sum()),
            valid_results=("score", "count"),
        )
        .reset_index()
    )

    totals = categorized.groupby("age_year").size().rename("total_games")
    grouped["total_games"] = grouped["age_year"].map(totals)

    if metric == "Popularidade":
        grouped["value"] = grouped["games"] / grouped["total_games"] * 100
    elif metric == "Win Rate":
        grouped["value"] = grouped["wins"] / grouped["valid_results"].replace(0, pd.NA) * 100
    else:
        grouped["value"] = grouped["draws"] / grouped["valid_results"].replace(0, pd.NA) * 100

    return grouped


def render_distribution(df, side, context=None, height=370):
    categorized = prepare_side_data(df, side, context)
    if categorized.empty:
        st.warning("Não foram encontradas partidas para essa análise.")
        return

    categories = (
        list(WHITE_CATEGORIES.values()) + ["Outros"]
        if side == "white"
        else list(BLACK_CATEGORIES[context].values()) + ["Outros"]
    )

    counts = (
        categorized["category"]
        .value_counts()
        .reindex(categories, fill_value=0)
        .rename_axis("Categoria")
        .reset_index(name="Partidas")
    )
    total = counts["Partidas"].sum()
    counts["Popularidade"] = counts["Partidas"] / total * 100 if total else 0

    fig = px.bar(
        counts,
        y="Categoria",
        x="Popularidade",
        orientation="h",
        text=counts["Popularidade"].map(lambda value: f"{value:.1f}%"),
        hover_data=["Partidas"],
        category_orders={"Categoria": categories},
        labels={"Popularidade": "Popularidade (%)", "Categoria": ""},
    )
    fig.update_traces(
        marker_color=SLATE,
        textposition="outside",
        cliponaxis=False,
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Popularidade: %{x:.1f}%<br>"
            "Partidas: %{customdata[0]:,.0f}<extra></extra>"
        ),
    )
    layout = base_layout(height)
    layout.update(
        showlegend=False,
        xaxis=dict(
            range=[0, max(float(counts["Popularidade"].max()) * 1.25, 10)],
            ticksuffix="%",
            gridcolor=GRID,
            zeroline=False,
            title="Popularidade (%)",
        ),
        yaxis=dict(autorange="reversed", showgrid=False, title=""),
    )
    fig.update_layout(**layout)
    st.plotly_chart(fig, use_container_width=True, config=PLOT_CONFIG)


def render_age_chart(df, side, metric, context=None, height=370):
    grouped = calculate_age_metrics(df, side, metric, context)
    if grouped.empty:
        st.warning("Não existem partidas suficientes com idade e informações de abertura.")
        return

    grouped = grouped.dropna(subset=["value"])
    if grouped.empty:
        st.warning("Não existem resultados válidos para essa seleção.")
        return

    category_order = (
        list(WHITE_CATEGORIES.values()) + ["Outros"]
        if side == "white"
        else list(BLACK_CATEGORIES[context].values()) + ["Outros"]
    )

    fig = px.line(
        grouped,
        x="age_year",
        y="value",
        color="category",
        markers=True,
        category_orders={"category": category_order},
        custom_data=["games", "total_games"],
        labels={"age_year": "Idade", "value": f"{metric} (%)", "category": "Abertura"},
    )
    fig.update_traces(
        line=dict(width=2.5),
        marker=dict(size=6),
        hovertemplate=(
            "Idade: %{x} anos<br>"
            "Abertura: %{fullData.name}<br>"
            f"{metric}: %{{y:.1f}}%<br>"
            "Partidas na abertura: %{customdata[0]}<br>"
            "Partidas no período: %{customdata[1]}"
            "<extra></extra>"
        ),
    )
    layout = base_layout(height)
    layout.update(
        hovermode="x unified",
        xaxis_title="Idade do campeão",
        yaxis_title=f"{metric} (%)",
        legend=dict(
            title=dict(text="Abertura"),
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            bgcolor="rgba(0,0,0,0)",
        ),
    )
    fig.update_layout(**layout)
    fig.update_xaxes(dtick=2, tickformat="d", showgrid=False, linecolor=AXIS_LINE)
    fig.update_yaxes(range=[0, 100], gridcolor=GRID, zeroline=False)
    st.plotly_chart(fig, use_container_width=True, config=PLOT_CONFIG)


def render_side_dashboard(df, side, metric, context=None):
    dist_col, trend_col = st.columns([1.15, 2.15], gap="medium")
    with dist_col:
        title = "Primeiras jogadas (Brancas)" if side == "white" else f"Respostas contra 1.{context}"
        st.markdown(f'<div class="panel-title">{esc(title)}</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-description">Distribuição geral no recorte selecionado.</div>', unsafe_allow_html=True)
        render_distribution(df, side, context, height=370)
    with trend_col:
        st.markdown(f'<div class="panel-title">Evolução por idade ({esc(metric)})</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="panel-description">{esc(METRIC_DESCRIPTIONS[metric])}</div>', unsafe_allow_html=True)
        render_age_chart(df, side, metric, context, height=370)


def render_individual_view(df, selected_player, metric, age_range, selected_precisions):
    player_df = df[df["player_name"].str.casefold() == selected_player.casefold()].copy()
    if age_range:
        player_df = player_df[player_df["age_year"].between(age_range[0], age_range[1])]
    if selected_precisions:
        player_df = player_df[player_df["date_precision"].isin(selected_precisions)]

    st.markdown(
        f'<div class="panel-title" style="font-size:1.3rem">{esc(selected_player)}</div>'
        f'<div class="panel-description">{esc(METRIC_DESCRIPTIONS[metric])}</div>',
        unsafe_allow_html=True,
    )

    render_metrics(player_df)

    white_tab, black_tab, data_tab = st.tabs(["♔ De brancas", "♚ De pretas", "Dados"])

    with white_tab:
        render_side_dashboard(player_df, "white", metric)

    with black_tab:
        top_bar_left, top_bar_right = st.columns([1.2, 2.1], vertical_alignment="center")
        with top_bar_left:
            context_label = st.radio(
                "Abertura do adversário",
                options=["1.e4", "1.d4", "1.c4"],
                horizontal=True,
                key="individual_black_context",
            )
        context = {"1.e4": "e4", "1.d4": "d4", "1.c4": "c4"}[context_label]
        black_df = prepare_side_data(player_df, "black", context)
        with top_bar_right:
            st.caption(
                f"Exibindo **{format_number(len(black_df))}** partidas de pretas contra **{context_label}**."
            )

        if black_df.empty:
            st.warning(f"Não foram encontradas partidas de pretas contra {context_label}.")
        else:
            render_side_dashboard(player_df, "black", metric, context)

    with data_tab:
        c1, c2 = st.columns(2)
        with c1:
            precision_counts = (
                player_df["date_precision"]
                .value_counts()
                .rename_axis("Precisão")
                .reset_index(name="Partidas")
            )
            st.markdown("**Precisão das datas**")
            st.dataframe(precision_counts, use_container_width=True, hide_index=True)
        with c2:
            result_counts = (
                player_df["player_result"]
                .value_counts()
                .rename_axis("Resultado")
                .reset_index(name="Partidas")
            )
            st.markdown("**Resultados**")
            st.dataframe(result_counts, use_container_width=True, hide_index=True)

        st.dataframe(player_df, use_container_width=True, hide_index=True, height=300)
        csv = player_df.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            "Exportar partidas em CSV",
            data=csv,
            file_name=f"{selected_player.lower()}_analysis.csv",
            mime="text/csv",
        )


def render_comparison_view(
    df,
    selected_players,
    side,
    selected_category,
    context,
    context_label,
    metric,
    age_range,
    selected_precisions,
):
    if not selected_players:
        st.info("Selecione pelo menos um campeão no painel lateral para comparar.")
        return

    subtitle = (
        f"Comparação da abertura {selected_category} com as brancas"
        if side == "white"
        else f"Comparação da resposta {selected_category} contra {context_label}"
    )
    st.markdown(
        f'<div class="panel-title" style="font-size:1.25rem">{esc(subtitle)}</div>'
        f'<div class="panel-description">{esc(METRIC_DESCRIPTIONS[metric])}</div>',
        unsafe_allow_html=True,
    )

    frames = []
    for player in selected_players:
        player_df = df[df["player_name"].str.casefold() == player.casefold()].copy()
        if age_range:
            player_df = player_df[player_df["age_year"].between(age_range[0], age_range[1])]
        if selected_precisions:
            player_df = player_df[player_df["date_precision"].isin(selected_precisions)]

        grouped = calculate_age_metrics(player_df, side, metric, context)
        if grouped.empty:
            continue
        selected_data = grouped[grouped["category"] == selected_category].copy()
        if selected_data.empty:
            continue
        selected_data["player"] = player
        frames.append(selected_data)

    if not frames:
        st.warning("Não existem dados suficientes para essa combinação de filtros.")
        return

    comparison = pd.concat(frames, ignore_index=True)

    chart_tab, table_tab = st.tabs(["Evolução por idade", "Tabela comparativa"])

    with chart_tab:
        fig = px.line(
            comparison,
            x="age_year",
            y="value",
            color="player",
            markers=True,
            custom_data=["games", "total_games"],
            labels={"age_year": "Idade", "value": f"{metric} (%)", "player": "Campeão"},
        )
        fig.update_traces(
            line=dict(width=2.6),
            marker=dict(size=6),
            hovertemplate=(
                "Idade: %{x} anos<br>"
                "Campeão: %{fullData.name}<br>"
                f"{metric}: %{{y:.1f}}%<br>"
                "Partidas na abertura: %{customdata[0]}<br>"
                "Partidas no período: %{customdata[1]}"
                "<extra></extra>"
            ),
        )
        layout = base_layout(440)
        layout.update(
            hovermode="x unified",
            xaxis_title="Idade do campeão",
            yaxis_title=f"{metric} (%)",
            legend=dict(
                title=dict(text="Campeão"),
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="left",
                x=0,
                bgcolor="rgba(0,0,0,0)",
            ),
        )
        fig.update_layout(**layout)
        fig.update_xaxes(dtick=2, tickformat="d", showgrid=False, linecolor=AXIS_LINE)
        fig.update_yaxes(range=[0, 100], gridcolor=GRID, zeroline=False)
        st.plotly_chart(fig, use_container_width=True, config=PLOT_CONFIG)

    with table_tab:
        table = (
            comparison.pivot(index="age_year", columns="player", values="value")
            .reset_index()
            .rename(columns={"age_year": "Idade"})
        )
        st.dataframe(table, use_container_width=True, hide_index=True, height=400)


def main():
    st.markdown(
        '<div class="app-heading"><div><div class="app-kicker">Chess Opening Observatory · Análise de jogadores</div>'
        '<h1>Repertório histórico dos campeões mundiais</h1></div>'
        '<div class="app-period">FONTE: PGN MENTOR · 16 CAMPEÕES</div></div>',
        unsafe_allow_html=True,
    )

    if not DATA_DIR.exists():
        st.error(f"Diretório de dados não encontrado: {DATA_DIR}")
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
    precisions = sorted(df["date_precision"].dropna().unique())
    valid_ages = df["age_year"].dropna()

    filter_col, content_col = st.columns([0.92, 2.35], gap="large")

    with filter_col:
        with st.container(border=True):
            st.markdown("<div class='filter-heading'>FILTROS DA ANÁLISE</div>", unsafe_allow_html=True)

            mode = st.radio(
                "Modo",
                options=["Individual", "Comparar campeões"],
                horizontal=True,
                key="analysis_mode",
            )

            if mode == "Individual":
                selected_player = st.selectbox(
                    "Campeão",
                    options=players,
                    index=players.index("Carlsen") if "Carlsen" in players else 0,
                    key="individual_player",
                )
            else:
                default_players = [
                    p for p in ["Carlsen", "Kasparov", "Karpov"] if p in players
                ]
                selected_players = st.multiselect(
                    "Campeões",
                    options=players,
                    default=default_players,
                    key="comparison_players",
                    placeholder="Selecione campeões",
                )
                side_label = st.radio(
                    "Lado",
                    options=["Brancas", "Pretas"],
                    horizontal=True,
                    key="comparison_side",
                )
                side = "white" if side_label == "Brancas" else "black"
                context = None
                context_label = None
                if side == "white":
                    selected_category = st.selectbox(
                        "Abertura de brancas",
                        options=list(WHITE_CATEGORIES.values()),
                        key="comparison_white_category",
                    )
                else:
                    context_label = st.selectbox(
                        "Abertura do adversário",
                        options=["1.e4", "1.d4", "1.c4"],
                        key="comparison_black_context",
                    )
                    context = {"1.e4": "e4", "1.d4": "d4", "1.c4": "c4"}[context_label]
                    selected_category = st.selectbox(
                        "Resposta de pretas",
                        options=list(BLACK_CATEGORIES[context].values()),
                        key="comparison_black_category",
                    )

            metric = st.selectbox(
                "Indicador",
                options=METRICS,
                index=0,
                key="global_metric",
            )

            age_range = None
            if not valid_ages.empty:
                min_age = int(valid_ages.min())
                max_age = int(valid_ages.max())
                if min_age < max_age:
                    age_range = st.slider(
                        "Faixa etária",
                        min_value=min_age,
                        max_value=max_age,
                        value=(min_age, max_age),
                        step=1,
                    )

            selected_precisions = st.multiselect(
                "Precisão das datas",
                options=precisions,
                default=precisions,
                key="global_precisions",
            )

            st.markdown(
                "<div class='filter-note'>Cada ponto nos gráficos de linha representa um ano completo de idade do campeão.</div>",
                unsafe_allow_html=True,
            )

    with content_col:
        if mode == "Individual":
            render_individual_view(
                df, selected_player, metric, age_range, selected_precisions
            )
        else:
            render_comparison_view(
                df,
                selected_players,
                side,
                selected_category,
                context,
                context_label,
                metric,
                age_range,
                selected_precisions,
            )

    st.divider()
    st.caption("Chess Opening Observatory  |  Fonte: PGN Mentor  |  Análise de 16 campeões mundiais")


main()