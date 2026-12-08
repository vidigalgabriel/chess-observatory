import html
from pathlib import Path

import duckdb
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "aggregated" / "all_analyses.parquet"

REQUIRED_COLUMNS = [
    "analysis",
    "decade",
    "category",
    "games",
    "popularity",
    "white_score",
    "draw_rate",
]

PERCENT_COLUMNS = ["popularity", "white_score", "draw_rate"]
DEFAULT_VISIBLE_OPENINGS = 6
MIN_GAMES_OPTIONS = [0, 10, 50, 100, 500, 1000, 5000, 10000]

BG = "#0E1311"
PANEL = "#151B18"
CREAM = "#EEEED2"
GREEN = "#769656"
MUTED = "#9AA59B"
GRID = "rgba(238, 238, 210, 0.08)"
FONT_STACK = "Instrument Sans, Arial, sans-serif"

st.set_page_config(
    page_title="Chess Opening Observatory",
    page_icon="♟",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=Instrument+Sans:wght@400;500;600;700&display=swap');

:root {
    color-scheme: dark;
}
.stApp {
    background:
        radial-gradient(ellipse at 50% -20%, rgba(118,150,86,.13), transparent 48%),
        #0E1311;
    font-family: 'Instrument Sans', sans-serif;
}
#MainMenu, footer {
    visibility: hidden;
}
header[data-testid="stHeader"] {
    background: rgba(14,19,17,.92);
}
.block-container {
    padding-top: 3.2rem;
    padding-bottom: 3.5rem;
    max-width: 1600px;
}
.hero {
    display: flex;
    align-items: center;
    gap: 18px;
    margin: .5rem 0 .25rem 0;
}
.board-mark {
    width: 88px;
    height: 40px;
    flex: none;
    border-radius: 7px;
    background: repeating-conic-gradient(#769656 0 25%, #EEEED2 0 50%) 0 0 / 20px 20px;
    box-shadow: 0 0 0 1px rgba(238,238,210,.22);
}
.main-title {
    font-family: 'Fraunces', Georgia, serif;
    font-size: clamp(2rem, 4vw, 3.15rem);
    font-weight: 700;
    letter-spacing: -.035em;
    line-height: 1.15;
    color: #EEEED2;
    margin: 0;
}
.subtitle {
    color: #A7B0A8;
    font-size: 1.02rem;
    margin: .6rem 0 1.7rem 0;
    max-width: 76ch;
    line-height: 1.6;
}
.section-title {
    font-family: 'Fraunces', Georgia, serif;
    font-size: 1.75rem;
    font-weight: 650;
    color: #EEEED2;
    margin: 1.4rem 0 .2rem 0;
}
.section-description {
    color: #9AA59B;
    font-size: .96rem;
    margin-bottom: 1.1rem;
    max-width: 80ch;
    line-height: 1.55;
}
.panel-title {
    font-size: 1.05rem;
    font-weight: 700;
    color: #EEEED2;
    margin: .3rem 0 .2rem 0;
}
.panel-description {
    color: #9AA59B;
    font-size: .9rem;
    margin-bottom: .9rem;
    line-height: 1.5;
}
.filter-shell {
    background: linear-gradient(135deg, rgba(28,38,31,.96), rgba(21,27,24,.96));
    border: 1px solid rgba(238,238,210,.12);
    border-radius: 15px;
    padding: 1rem 1.1rem .35rem 1.1rem;
    margin: 1.4rem 0 1.2rem 0;
}
.filter-heading {
    color: #EEEED2;
    font-family: 'Fraunces', Georgia, serif;
    font-size: 1.2rem;
    margin: 0 0 .1rem 0;
}
.filter-caption {
    color: #9AA59B;
    font-size: .86rem;
    margin-bottom: .8rem;
}
div[data-testid="stMetric"] {
    background: #151B18;
    border: 1px solid rgba(238,238,210,.10);
    border-left: 3px solid #769656;
    padding: 15px 17px;
    border-radius: 11px;
    min-height: 105px;
}
div[data-testid="stMetricLabel"] p {
    font-size: .84rem;
    color: #9AA59B;
}
div[data-testid="stMetricValue"] {
    font-family: 'Fraunces', Georgia, serif;
    font-size: 1.55rem;
    font-weight: 650;
    color: #EEEED2;
}
button[data-baseweb="tab"] {
    font-weight: 600;
}
div[data-testid="stTabs"] button[role="tab"] {
    padding-top: .8rem;
    padding-bottom: .8rem;
}
div[data-testid="stDownloadButton"] button,
.stButton button {
    border-radius: 9px;
}
div[data-testid="stDataFrame"] {
    border: 1px solid rgba(238,238,210,.10);
    border-radius: 10px;
}
hr {
    margin-top: 1.5rem;
    margin-bottom: 1.5rem;
    border-color: rgba(238,238,210,.10);
}
.about-card {
    background: #151B18;
    border: 1px solid rgba(238,238,210,.10);
    border-radius: 13px;
    padding: 1.15rem 1.25rem;
    height: 100%;
}
.about-card h3 {
    color: #EEEED2;
    font-family: 'Fraunces', Georgia, serif;
    font-size: 1.2rem;
    margin: 0 0 .55rem 0;
}
.about-card p, .about-card li {
    color: #A7B0A8;
    line-height: 1.6;
    font-size: .92rem;
}
.about-kicker {
    color: #9CCB6E;
    text-transform: uppercase;
    letter-spacing: .12em;
    font-size: .72rem;
    font-weight: 700;
    margin-bottom: .35rem;
}
@media (max-width: 700px) {
    .block-container {
        padding-top: 2rem;
        padding-left: 1rem;
        padding-right: 1rem;
    }
    .hero {
        align-items: flex-start;
        gap: 12px;
    }
    .board-mark {
        width: 56px;
        height: 28px;
        background-size: 14px 14px;
    }
}
</style>
""",
    unsafe_allow_html=True,
)

ANALYSIS_NAMES = {
    "01_first_move": "Primeiro lance das brancas",
    "02_e4_responses": "Defesas contra 1.e4",
    "03_d4_responses": "Defesas contra 1.d4",
    "04_c4_responses": "Defesas contra 1.c4 (Inglesa)",
    "05_nf3_responses": "Defesas contra 1.Nf3 (Réti)",
    "06_sicilian_variants": "Defesa Siciliana: variantes",
    "07_french_variants": "Defesa Francesa: variantes",
    "08_caro_kann_variants": "Defesa Caro-Kann: variantes",
    "09_open_games": "Jogos abertos (1.e4 e5)",
    "10_d4_openings": "Aberturas do peão da dama (1.d4)",
}

ANALYSIS_DESCRIPTIONS = {
    "01_first_move": "Quais primeiros lances as brancas escolhem e como cada um se saiu ao longo da história.",
    "02_e4_responses": "Como as pretas respondem quando as brancas abrem com 1.e4.",
    "03_d4_responses": "Principais sistemas e defesas jogados contra 1.d4.",
    "04_c4_responses": "Respostas mais frequentes à Abertura Inglesa (1.c4).",
    "05_nf3_responses": "Respostas mais frequentes ao lance 1.Nf3.",
    "06_sicilian_variants": "Como as principais variantes da Defesa Siciliana ganharam ou perderam espaço.",
    "07_french_variants": "Como as principais linhas da Defesa Francesa evoluíram ao longo das décadas.",
    "08_caro_kann_variants": "Como as principais linhas da Defesa Caro-Kann evoluíram ao longo das décadas.",
    "09_open_games": "Principais aberturas após 1.e4 e5 2.Nf3 Nc6.",
    "10_d4_openings": "Principais estruturas e defesas que começam com 1.d4.",
}

METRICS = {
    "Popularidade": {
        "column": "popularity",
        "short": "Popularidade",
        "description": "Participação da abertura no total de partidas do tema, em cada década.",
    },
    "Desempenho das brancas": {
        "column": "white_score",
        "short": "Score das brancas",
        "description": "Pontos das brancas por partida: vitória vale 1 e empate vale 0,5. Acima de 50% favorece as brancas.",
    },
    "Taxa de empates": {
        "column": "draw_rate",
        "short": "Empates",
        "description": "Percentual das partidas que terminaram empatadas.",
    },
}

PALETTE = (
    px.colors.qualitative.Vivid
    + px.colors.qualitative.Set2
    + px.colors.qualitative.Pastel
    + px.colors.qualitative.Light24
    + px.colors.qualitative.Set3
)


def fmt_int(value):
    return f"{int(round(value)):,}".replace(",", ".")


def fmt_min_games(value):
    return "Sem mínimo" if value == 0 else fmt_int(value)


def section(title, description=""):
    st.markdown(
        f'<div class="section-title">{html.escape(title)}</div>',
        unsafe_allow_html=True,
    )
    if description:
        st.markdown(
            f'<div class="section-description">{html.escape(description)}</div>',
            unsafe_allow_html=True,
        )


def panel(title, description=""):
    st.markdown(
        f'<div class="panel-title">{html.escape(title)}</div>',
        unsafe_allow_html=True,
    )
    if description:
        st.markdown(
            f'<div class="panel-description">{html.escape(description)}</div>',
            unsafe_allow_html=True,
        )


def base_layout(height):
    return dict(
        template="plotly_dark",
        height=height,
        separators=",.",
        margin=dict(l=10, r=10, t=35, b=10),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT_STACK, size=13, color="#E8EAE3"),
        hoverlabel=dict(
            bgcolor=PANEL,
            bordercolor="rgba(238,238,210,0.25)",
            font=dict(family=FONT_STACK, size=13, color="#E8EAE3"),
        ),
    )


@st.cache_data(show_spinner="Carregando dados…")
def load_raw(path):
    con = duckdb.connect()
    try:
        return con.execute("SELECT * FROM read_parquet(?)", [path]).df()
    finally:
        con.close()


@st.cache_data(show_spinner=False)
def prepare(raw):
    df = raw[REQUIRED_COLUMNS].copy()
    df["decade"] = pd.to_numeric(df["decade"], errors="coerce")
    for column in ["games"] + PERCENT_COLUMNS:
        df[column] = pd.to_numeric(df[column], errors="coerce")
    df = df.dropna(subset=["decade", "category", "analysis"])
    df["decade"] = df["decade"].astype(int)
    df["category"] = df["category"].astype(str)
    df["analysis"] = df["analysis"].astype(str)
    df["games"] = df["games"].fillna(0)
    for column in PERCENT_COLUMNS:
        if df[column].notna().any() and df[column].max() <= 1.0:
            df[column] = df[column] * 100
    df = df.drop_duplicates(subset=["analysis", "category", "decade"])
    return df.reset_index(drop=True)


if not DATA.exists():
    st.error("Base agregada não encontrada. Execute primeiro o gerador de análises.")
    st.stop()

raw_df = load_raw(str(DATA))
missing_columns = set(REQUIRED_COLUMNS) - set(raw_df.columns)

if missing_columns:
    st.error("A base está sem as colunas: " + ", ".join(sorted(missing_columns)))
    st.stop()

df = prepare(raw_df)

if df.empty:
    st.warning("A base não possui dados válidos.")
    st.stop()

COLOR_MAP = {
    category: PALETTE[i % len(PALETTE)]
    for i, category in enumerate(sorted(df["category"].unique()))
}

st.markdown(
    """
<div class="hero">
    <div class="board-mark"></div>
    <h1 class="main-title">Chess Opening Observatory</h1>
</div>
<div class="subtitle">
    Uma exploração histórica da teoria de aberturas: acompanhe tendências,
    compare variantes e observe como os resultados mudaram ao longo das décadas.
</div>
""",
    unsafe_allow_html=True,
)

analysis_ids = sorted(df["analysis"].unique())

with st.container():
    st.markdown(
        '<div class="filter-heading">Explore as partidas</div>'
        '<div class="filter-caption">Defina o recorte da análise e escolha o que deseja comparar.</div>',
        unsafe_allow_html=True,
    )
    filter_col1, filter_col2 = st.columns([1.25, 1])
    with filter_col1:
        selected_analysis = st.selectbox(
            "Análise",
            analysis_ids,
            format_func=lambda x: ANALYSIS_NAMES.get(x, x.replace("_", " ").title()),
        )
    analysis_df = df[df["analysis"] == selected_analysis].copy()
    available_decades = sorted(analysis_df["decade"].unique())

    if not available_decades:
        st.warning("Não há dados para este tema.")
        st.stop()

    with filter_col2:
        if len(available_decades) > 1:
            selected_period = st.select_slider(
                "Período histórico",
                options=available_decades,
                value=(available_decades[0], available_decades[-1]),
                format_func=lambda x: f"{x}s",
                key=f"period_{selected_analysis}",
            )
        else:
            selected_period = (available_decades[0], available_decades[0])
            st.caption(f"Período disponível: {available_decades[0]}s")

    overall_totals = (
        analysis_df.groupby("category")["games"]
        .sum()
        .sort_values(ascending=False)
    )
    opening_options = list(overall_totals.index)

    filter_col3, filter_col4, filter_col5 = st.columns([1.7, 1, 1])
    with filter_col3:
        selected_openings = st.multiselect(
            "Variantes exibidas",
            options=opening_options,
            default=opening_options[:DEFAULT_VISIBLE_OPENINGS],
            key=f"openings_{selected_analysis}",
            help="As opções estão ordenadas da mais jogada para a menos jogada.",
            placeholder="Escolha uma ou mais variantes",
        )
    with filter_col4:
        selected_metric = st.selectbox(
            "Métrica",
            list(METRICS.keys()),
            index=0,
        )
    with filter_col5:
        min_games = st.selectbox(
            "Mínimo de partidas por década",
            options=MIN_GAMES_OPTIONS,
            index=0,
            format_func=fmt_min_games,
        )

metric_column = METRICS[selected_metric]["column"]
metric_short = METRICS[selected_metric]["short"]

if not selected_openings:
    st.info("Escolha ao menos uma variante para visualizar os gráficos.")
    st.stop()

period_df = analysis_df[
    analysis_df["decade"].between(selected_period[0], selected_period[1])
    & analysis_df["category"].isin(selected_openings)
].copy()

if period_df.empty:
    st.warning("Nenhum dado encontrado para os filtros escolhidos.")
    st.stop()

period_totals = (
    period_df.groupby("category")["games"]
    .sum()
    .sort_values(ascending=False)
)
ordered_categories = list(period_totals.index)
decades = list(range(int(selected_period[0]), int(selected_period[1]) + 1, 10))
decade_labels = [f"{d}s" for d in decades]

plot_df = period_df.copy()
plot_df[metric_column] = plot_df[metric_column].where(plot_df["games"] >= min_games)
has_values = plot_df[metric_column].notna().any()

total_games = int(period_df["games"].sum())
top_opening = period_totals.index[0] if period_totals.iloc[0] > 0 else "—"

metric_cols = st.columns(4)
with metric_cols[0]:
    st.metric("Partidas analisadas", fmt_int(total_games))
with metric_cols[1]:
    st.metric("Variantes comparadas", len(ordered_categories))
with metric_cols[2]:
    st.metric("Variante mais jogada", top_opening)
with metric_cols[3]:
    st.metric("Período", f"{selected_period[0]}s–{selected_period[1]}s")

analysis_title = ANALYSIS_NAMES.get(selected_analysis, selected_analysis)
analysis_description = ANALYSIS_DESCRIPTIONS.get(selected_analysis, "")
section(analysis_title, analysis_description)

tab_evolution, tab_heatmap, tab_results, tab_summary, tab_data, tab_about = st.tabs(
    ["Evolução", "Mapa de calor", "Resultados", "Resumo", "Dados completos", "Sobre o projeto"]
)

with tab_evolution:
    panel(
        f"{metric_short} por década",
        "Cada linha representa uma variante. Passe o mouse sobre os pontos para consultar o valor e o volume de partidas.",
    )
    if not has_values:
        st.info("Nenhuma década atinge o mínimo de partidas escolhido. Reduza o filtro de partidas.")
    else:
        fig = go.Figure()
        for category in ordered_categories:
            series = (
                plot_df[plot_df["category"] == category]
                .set_index("decade")
                .reindex(decades)
            )
            fig.add_trace(
                go.Scatter(
                    x=decade_labels,
                    y=series[metric_column].tolist(),
                    name=category,
                    mode="lines+markers",
                    connectgaps=False,
                    line=dict(color=COLOR_MAP[category], width=2.6),
                    marker=dict(
                        size=7,
                        color=COLOR_MAP[category],
                        line=dict(width=1, color=BG),
                    ),
                    customdata=series["games"].fillna(0).tolist(),
                    hovertemplate=(
                        "<b>%{fullData.name}</b><br>"
                        "Década: %{x}<br>"
                        f"{metric_short}: "
                        "%{y:.1f}%<br>"
                        "Partidas: %{customdata:,.0f}"
                        "<extra></extra>"
                    ),
                )
            )

        layout = base_layout(590)
        layout.update(
            hovermode="closest",
            legend=dict(
                title=dict(text="Variantes"),
                orientation="v",
                yanchor="top",
                y=1,
                xanchor="left",
                x=1.01,
                bgcolor="rgba(0,0,0,0)",
            ),
            xaxis=dict(
                title="Década",
                type="category",
                categoryorder="array",
                categoryarray=decade_labels,
                showgrid=False,
                zeroline=False,
            ),
            yaxis=dict(
                title=metric_short,
                ticksuffix="%",
                gridcolor=GRID,
                zeroline=False,
            ),
        )
        fig.update_layout(**layout)

        if metric_column == "white_score":
            values = plot_df[metric_column].dropna()
            low = min(values.min(), 50) - 3
            high = max(values.max(), 50) + 3
            fig.update_yaxes(range=[low, high])
            fig.add_hline(
                y=50,
                line_dash="dot",
                line_color="rgba(238,238,210,0.45)",
                annotation_text="Equilíbrio (50%)",
                annotation_position="top left",
                annotation_font=dict(color=MUTED, size=12),
            )
        else:
            fig.update_yaxes(rangemode="tozero")

        st.plotly_chart(
            fig,
            width="stretch",
            config={"displaylogo": False, "responsive": True},
        )

with tab_heatmap:
    panel(
        f"{metric_short}: variantes por década",
        "Cada célula representa uma variante em uma década. Células vazias indicam ausência de dados ou volume abaixo do mínimo selecionado.",
    )
    if not has_values:
        st.info("Nenhuma década atinge o mínimo de partidas escolhido. Reduza o filtro de partidas.")
    else:
        value_grid = plot_df.pivot_table(
            index="category",
            columns="decade",
            values=metric_column,
            aggfunc="first",
        ).reindex(index=ordered_categories, columns=decades)
        games_grid = plot_df.pivot_table(
            index="category",
            columns="decade",
            values="games",
            aggfunc="first",
        ).reindex(index=ordered_categories, columns=decades).fillna(0)

        heat = go.Figure(
            go.Heatmap(
                z=value_grid.values,
                x=decade_labels,
                y=ordered_categories,
                customdata=games_grid.values,
                colorscale=[[0, "#18221C"], [0.5, GREEN], [1, "#E4F0C8"]],
                xgap=3,
                ygap=3,
                hoverongaps=False,
                texttemplate="%{z:.1f}",
                textfont=dict(size=12),
                colorbar=dict(
                    title=dict(text=metric_short),
                    ticksuffix="%",
                    outlinewidth=0,
                ),
                hovertemplate=(
                    "<b>%{y}</b><br>"
                    "Década: %{x}<br>"
                    + metric_short
                    + ": %{z:.1f}%<br>"
                    "Partidas: %{customdata:,.0f}"
                    "<extra></extra>"
                ),
            )
        )
        heat_layout = base_layout(max(340, 48 * len(ordered_categories) + 130))
        heat_layout.update(
            xaxis=dict(title="Década", type="category", showgrid=False, side="bottom"),
            yaxis=dict(autorange="reversed", showgrid=False, title=""),
        )
        heat.update_layout(**heat_layout)
        st.plotly_chart(
            heat,
            width="stretch",
            config={"displaylogo": False, "responsive": True},
        )

results_valid = period_df.dropna(subset=["white_score", "draw_rate"]).copy()
results_valid = results_valid[results_valid["games"] > 0]

with tab_results:
    panel(
        "Distribuição dos resultados",
        "Participação de vitórias das brancas, empates e vitórias das pretas no período selecionado, ponderada pelo número de partidas.",
    )
    if results_valid.empty:
        st.info("Não há dados de resultados para os filtros escolhidos.")
    else:
        results_valid["score_weighted"] = results_valid["white_score"] * results_valid["games"]
        results_valid["draw_weighted"] = results_valid["draw_rate"] * results_valid["games"]
        results = results_valid.groupby("category").agg(
            games=("games", "sum"),
            score_weighted=("score_weighted", "sum"),
            draw_weighted=("draw_weighted", "sum"),
        )
        results["draw"] = results["draw_weighted"] / results["games"]
        results["white"] = (
            results["score_weighted"] / results["games"] - results["draw"] / 2
        ).clip(lower=0)
        results["black"] = (100 - results["white"] - results["draw"]).clip(lower=0)
        results = results.sort_values("games", ascending=False)

        results_fig = go.Figure()
        for key, label, color, text_color in [
            ("white", "Vitórias das brancas", CREAM, "#1A1F1C"),
            ("draw", "Empates", "#7C877F", "#F4F5EE"),
            ("black", "Vitórias das pretas", GREEN, "#F4F5EE"),
        ]:
            results_fig.add_trace(
                go.Bar(
                    y=results.index.tolist(),
                    x=results[key].tolist(),
                    name=label,
                    orientation="h",
                    marker=dict(color=color, line=dict(width=0)),
                    text=results[key].tolist(),
                    texttemplate="%{x:.1f}%",
                    textposition="inside",
                    insidetextanchor="middle",
                    textfont=dict(color=text_color, size=12),
                    customdata=results["games"].tolist(),
                    hovertemplate=(
                        "<b>%{y}</b><br>"
                        + label
                        + ": %{x:.1f}%<br>"
                        "Partidas: %{customdata:,.0f}"
                        "<extra></extra>"
                    ),
                )
            )
        results_layout = base_layout(max(340, 52 * len(results) + 140))
        results_layout.update(
            barmode="stack",
            bargap=0.35,
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="left",
                x=0,
                bgcolor="rgba(0,0,0,0)",
            ),
            xaxis=dict(
                range=[0, 100],
                ticksuffix="%",
                gridcolor=GRID,
                zeroline=False,
                title="Participação nos resultados",
            ),
            yaxis=dict(autorange="reversed", showgrid=False, title=""),
        )
        results_fig.update_layout(**results_layout)
        st.plotly_chart(
            results_fig,
            width="stretch",
            config={"displaylogo": False, "responsive": True},
        )

with tab_summary:
    panel(
        "Resumo por variante",
        "Indicadores consolidados para o período e as variantes selecionadas.",
    )
    summary = period_df.groupby("category").agg(
        games=("games", "sum"),
        popularity=("popularity", "mean"),
    )
    if not results_valid.empty:
        weighted = results_valid.groupby("category").agg(
            games_valid=("games", "sum"),
            score_weighted=("score_weighted", "sum"),
            draw_weighted=("draw_weighted", "sum"),
        )
        weighted["white_score"] = weighted["score_weighted"] / weighted["games_valid"]
        weighted["draw_rate"] = weighted["draw_weighted"] / weighted["games_valid"]
        summary = summary.join(weighted[["white_score", "draw_rate"]], how="left")
    else:
        summary["white_score"] = float("nan")
        summary["draw_rate"] = float("nan")

    popularity_valid = period_df.dropna(subset=["popularity"])
    if not popularity_valid.empty:
        peak_index = popularity_valid.groupby("category")["popularity"].idxmax()
        peak = popularity_valid.loc[peak_index].set_index("category")["decade"]
        summary["peak"] = peak.map(lambda d: f"{int(d)}s")
    else:
        summary["peak"] = None

    summary = summary.sort_values("games", ascending=False).reset_index()
    summary = summary.rename(
        columns={
            "category": "Variante",
            "games": "Partidas",
            "popularity": "Popularidade média",
            "white_score": "Score das brancas",
            "draw_rate": "Taxa de empates",
            "peak": "Década de maior popularidade",
        }
    )
    st.dataframe(
        summary,
        width="stretch",
        hide_index=True,
        column_config={
            "Partidas": st.column_config.NumberColumn(format="%d"),
            "Popularidade média": st.column_config.NumberColumn(format="%.1f%%"),
            "Score das brancas": st.column_config.NumberColumn(format="%.1f%%"),
            "Taxa de empates": st.column_config.NumberColumn(format="%.1f%%"),
        },
    )

with tab_data:
    panel(
        "Base utilizada nesta visualização",
        "Registros agregados por década e variante que alimentam os gráficos.",
    )
    display_df = (
        period_df[
            ["decade", "category", "games", "popularity", "white_score", "draw_rate"]
        ]
        .sort_values(["decade", "category"])
        .rename(
            columns={
                "decade": "Década",
                "category": "Variante",
                "games": "Partidas",
                "popularity": "Popularidade (%)",
                "white_score": "Score das brancas (%)",
                "draw_rate": "Taxa de empates (%)",
            }
        )
    )
    st.dataframe(
        display_df,
        width="stretch",
        hide_index=True,
        column_config={
            "Década": st.column_config.NumberColumn(format="%d"),
            "Partidas": st.column_config.NumberColumn(format="%d"),
            "Popularidade (%)": st.column_config.NumberColumn(format="%.2f"),
            "Score das brancas (%)": st.column_config.NumberColumn(format="%.2f"),
            "Taxa de empates (%)": st.column_config.NumberColumn(format="%.2f"),
        },
    )
    st.download_button(
        "Baixar dados em CSV",
        data=display_df.to_csv(index=False).encode("utf-8-sig"),
        file_name=f"{selected_analysis}.csv",
        mime="text/csv",
    )

with tab_about:
    section("Sobre o Chess Opening Observatory")
    st.markdown(
        """
O **Chess Opening Observatory** é um projeto de análise de dados dedicado a observar
como as aberturas de xadrez evoluíram ao longo do tempo. A proposta é transformar
um grande conjunto histórico de partidas em indicadores e visualizações que permitam
comparar a popularidade das linhas e seus resultados.

O recorte temporal contempla partidas entre **1850 e 2026**, agrupadas por década.
As visualizações são interativas: é possível selecionar temas, variantes, períodos
e métricas para explorar diferentes aspectos da evolução das aberturas.
"""
    )

    about_col1, about_col2 = st.columns(2)
    with about_col1:
        st.markdown(
            """
<div class="about-card">
    <div class="about-kicker">Dados</div>
    <h3>Base histórica</h3>
    <p>O projeto utiliza a Lumbra's Gigabase TrustedIdentity, com mais de 5,5 milhões
    de partidas presenciais (OTB). Os dados foram processados em lotes e armazenados
    em arquivos Parquet para permitir análises eficientes.</p>
</div>
""",
            unsafe_allow_html=True,
        )
    with about_col2:
        st.markdown(
            """
<div class="about-card">
    <div class="about-kicker">Referência de aberturas</div>
    <h3>Classificação</h3>
    <p>As análises de variantes utilizam sequências de lances e referências de aberturas
    para agrupar partidas em temas comparáveis. Algumas classificações são heurísticas
    e podem não representar todas as transposições ou linhas possíveis.</p>
</div>
""",
            unsafe_allow_html=True,
        )

    st.markdown("### Como interpretar as métricas")
    metric_info1, metric_info2, metric_info3 = st.columns(3)
    with metric_info1:
        st.markdown(
            """
<div class="about-card">
    <h3>Popularidade</h3>
    <p>Percentual de partidas de uma variante em relação ao total de partidas
    do tema naquela década.</p>
</div>
""",
            unsafe_allow_html=True,
        )
    with metric_info2:
        st.markdown(
            """
<div class="about-card">
    <h3>Score das brancas</h3>
    <p>Pontuação média das brancas: vitória vale 1 ponto, empate vale 0,5
    e derrota vale 0. Um valor acima de 50% indica maior pontuação média das brancas.</p>
</div>
""",
            unsafe_allow_html=True,
        )
    with metric_info3:
        st.markdown(
            """
<div class="about-card">
    <h3>Taxa de empates</h3>
    <p>Percentual de partidas da variante que terminaram empatadas no período analisado.</p>
</div>
""",
            unsafe_allow_html=True,
        )

    st.markdown("### Tecnologias e metodologia")
    st.markdown(
        """
- **Python** para processamento e análise.
- **python-chess** para leitura e interpretação de partidas PGN.
- **DuckDB, Pandas e PyArrow** para consulta, transformação e armazenamento.
- **Plotly e Streamlit** para visualizações e aplicação interativa.
- Os indicadores são agregados por década e variante; os filtros alteram o recorte exibido,
  sem modificar os dados originais.
"""
    )

    st.markdown("### Limitações")
    st.markdown(
        """
A base reúne partidas de diferentes épocas, níveis de força, eventos e fontes.
A cobertura histórica não é uniforme entre décadas, e a classificação das variantes
pode ter limitações em posições que transponham entre diferentes ordens de lances.
Por isso, os resultados devem ser interpretados como tendências observadas no conjunto
de dados, e não como uma representação completa de todas as partidas jogadas em cada época.
"""
    )

st.divider()
st.caption(
    "Chess Opening Observatory  |  Partidas presenciais (OTB)  |  1850–2026"
)
