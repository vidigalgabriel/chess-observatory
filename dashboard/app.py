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

INK = "#101828"
PAPER = "#F4F6F9"
SLATE = "#5B7A99"
MUTED = "#5C6B7F"
AMBER = "#F2B134"
UP = "#1F8A5B"
DOWN = "#C2412D"
GRID = "rgba(16, 24, 40, 0.09)"
AXIS_LINE = "rgba(16, 24, 40, 0.28)"
FONT_STACK = "Figtree, Arial, sans-serif"

PLOT_CONFIG = {
    "displaylogo": False,
    "responsive": True,
    "modeBarButtonsToRemove": ["lasso2d", "select2d"],
}

st.set_page_config(
    page_title="Chess Opening Observatory",
    page_icon="♟",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Figtree:wght@400;500;600;700&display=swap');

:root {
    color-scheme: light;
}
.stApp {
    background: #F4F6F9;
    color: #101828;
    font-family: 'Figtree', sans-serif;
}
#MainMenu, footer {
    visibility: hidden;
}
header[data-testid="stHeader"] {
    background: transparent;
}
.block-container {
    padding-top: 2.4rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}
section[data-testid="stSidebar"] {
    background: #E9EEF4;
    border-right: 1px solid rgba(16, 24, 40, 0.10);
}
.side-title {
    font-family: 'Bricolage Grotesque', Georgia, serif;
    font-weight: 800;
    font-size: 1.45rem;
    letter-spacing: -0.02em;
    color: #101828;
    margin: 0.2rem 0 0.15rem 0;
}
.side-note {
    color: #5C6B7F;
    font-size: 0.88rem;
    line-height: 1.5;
    margin-bottom: 0.6rem;
}
.hero {
    position: relative;
    overflow: hidden;
    background: #101828;
    border-radius: 22px;
    padding: 2rem 2.4rem 2.1rem 2.4rem;
    margin-bottom: 1.1rem;
}
.hero::after {
    content: "";
    position: absolute;
    top: 0;
    right: 0;
    bottom: 0;
    width: 52%;
    background: repeating-conic-gradient(rgba(255, 255, 255, 0.075) 0 25%, transparent 0 50%) 0 0 / 64px 64px;
    -webkit-mask-image: linear-gradient(to left, #000 10%, transparent 95%);
    mask-image: linear-gradient(to left, #000 10%, transparent 95%);
    pointer-events: none;
}
.hero > * {
    position: relative;
    z-index: 1;
}
.hero-brand {
    color: #F2B134;
    font-weight: 600;
    font-size: 0.95rem;
    margin-bottom: 1.1rem;
}
.hero-brand span {
    color: #8D9BB0;
    font-weight: 500;
    margin-left: 12px;
}
.hero-title {
    font-family: 'Bricolage Grotesque', Georgia, serif;
    font-weight: 800;
    font-size: clamp(2rem, 4.4vw, 3.5rem);
    letter-spacing: -0.03em;
    line-height: 1.05;
    color: #F5F7FA;
    max-width: 22ch;
}
.hero-text {
    color: #B9C4D4;
    font-size: 1.05rem;
    line-height: 1.6;
    margin-top: 0.8rem;
    max-width: 60ch;
}
.chips {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    margin-top: 1.4rem;
}
.chip {
    background: rgba(255, 255, 255, 0.09);
    border: 1px solid rgba(255, 255, 255, 0.18);
    color: #DDE4EE;
    border-radius: 999px;
    padding: 6px 15px;
    font-size: 0.9rem;
}
.chip b {
    color: #F2B134;
    font-weight: 700;
}
.kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 14px;
    margin: 0 0 1.8rem 0;
}
.kpi {
    background: #FFFFFF;
    border: 1px solid rgba(16, 24, 40, 0.09);
    border-top: 4px solid var(--tone, #5B7A99);
    border-radius: 14px;
    padding: 15px 18px 16px 18px;
}
.kpi-label {
    color: #5C6B7F;
    font-size: 0.86rem;
    font-weight: 600;
}
.kpi-value {
    font-family: 'Bricolage Grotesque', Georgia, serif;
    font-weight: 700;
    font-size: 1.4rem;
    letter-spacing: -0.015em;
    line-height: 1.2;
    margin: 0.35rem 0 0.3rem 0;
    overflow-wrap: anywhere;
}
.kpi-detail {
    color: #5C6B7F;
    font-size: 0.86rem;
    line-height: 1.45;
}
.panel-title {
    font-family: 'Bricolage Grotesque', Georgia, serif;
    font-weight: 700;
    font-size: 1.3rem;
    letter-spacing: -0.015em;
    color: #101828;
    margin: 0.6rem 0 0.15rem 0;
}
.panel-description {
    color: #5C6B7F;
    font-size: 0.93rem;
    line-height: 1.55;
    margin-bottom: 0.9rem;
    max-width: 85ch;
}
.card {
    background: #FFFFFF;
    border: 1px solid rgba(16, 24, 40, 0.09);
    border-radius: 14px;
    padding: 1.1rem 1.25rem;
    height: 100%;
}
.card h3 {
    font-family: 'Bricolage Grotesque', Georgia, serif;
    font-weight: 700;
    font-size: 1.12rem;
    margin: 0 0 0.5rem 0;
    color: #101828;
}
.card p {
    color: #4A5A70;
    font-size: 0.93rem;
    line-height: 1.6;
    margin: 0;
}
div[data-testid="stPlotlyChart"] {
    background: #FFFFFF;
    border: 1px solid rgba(16, 24, 40, 0.09);
    border-radius: 14px;
    padding: 12px 10px 4px 10px;
}
div[data-testid="stDataFrame"] {
    border: 1px solid rgba(16, 24, 40, 0.10);
    border-radius: 12px;
    overflow: hidden;
}
div[data-testid="stTabs"] button[role="tab"] {
    font-weight: 600;
    font-size: 0.98rem;
    padding-top: 0.8rem;
    padding-bottom: 0.8rem;
}
div[data-testid="stDownloadButton"] button,
.stButton button {
    border-radius: 9px;
    font-weight: 600;
}
hr {
    border-color: rgba(16, 24, 40, 0.10);
}
@media (max-width: 1100px) {
    .kpi-grid {
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }
}
@media (max-width: 640px) {
    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
        padding-top: 1.6rem;
    }
    .hero {
        padding: 1.5rem 1.3rem 1.6rem 1.3rem;
    }
    .kpi-grid {
        grid-template-columns: minmax(0, 1fr);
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
        "caption": "Quanto a variante é jogada",
        "description": "Participação da variante no total de partidas do tema, em cada década.",
    },
    "Desempenho das brancas": {
        "column": "white_score",
        "short": "Score das brancas",
        "caption": "Pontos das brancas por partida",
        "description": "Pontos das brancas por partida: vitória vale 1 e empate vale 0,5. Acima de 50% favorece as brancas.",
    },
    "Taxa de empates": {
        "column": "draw_rate",
        "short": "Empates",
        "caption": "Partidas que terminam empatadas",
        "description": "Percentual das partidas que terminaram empatadas.",
    },
}

CHART_VIEWS = ["Linhas", "Mapa de calor", "Participação"]

PALETTE = (
    px.colors.qualitative.Bold
    + px.colors.qualitative.Dark24
    + px.colors.qualitative.Safe
    + px.colors.qualitative.Vivid
)


def esc(value):
    return html.escape(str(value))


def fmt_int(value):
    return f"{int(round(value)):,}".replace(",", ".")


def fmt_pct(value, digits=1):
    return f"{value:.{digits}f}".replace(".", ",") + "%"


def fmt_pp(value):
    return f"{value:+.1f}".replace(".", ",") + " p.p."


def fmt_min_games(value):
    return "Sem mínimo" if value == 0 else fmt_int(value)


def analysis_label(value):
    return ANALYSIS_NAMES.get(value, str(value).replace("_", " ").title())


def panel(title, description=""):
    st.markdown(
        f'<div class="panel-title">{esc(title)}</div>',
        unsafe_allow_html=True,
    )
    if description:
        st.markdown(
            f'<div class="panel-description">{esc(description)}</div>',
            unsafe_allow_html=True,
        )


def card(title, text):
    return (
        '<div class="card">'
        f"<h3>{esc(title)}</h3>"
        f"<p>{esc(text)}</p>"
        "</div>"
    )


def kpi(label, value, detail, tone):
    return (
        f'<div class="kpi" style="--tone:{tone}">'
        f'<div class="kpi-label">{esc(label)}</div>'
        f'<div class="kpi-value">{esc(value)}</div>'
        f'<div class="kpi-detail">{esc(detail)}</div>'
        "</div>"
    )


def ensure_choice(key, options):
    if key in st.session_state and st.session_state[key] not in options:
        del st.session_state[key]


def set_openings(key, values):
    st.session_state[key] = list(values)


def reset_filters():
    for key in list(st.session_state.keys()):
        if key.startswith(("period_", "openings_", "focus_", "variant_")) or key in (
            "metric",
            "min_games",
            "chart_view",
            "smooth",
        ):
            del st.session_state[key]


def base_layout(height):
    return dict(
        template="plotly_white",
        height=height,
        separators=",.",
        margin=dict(l=10, r=10, t=30, b=10),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT_STACK, size=13, color=INK),
        hoverlabel=dict(
            bgcolor=INK,
            bordercolor=INK,
            font=dict(family=FONT_STACK, size=13, color="#FFFFFF"),
        ),
    )


def weighted_results(frame):
    valid = frame.dropna(subset=["white_score", "draw_rate"])
    valid = valid[valid["games"] > 0]
    columns = ["games", "white_score", "draw_rate", "white", "draw", "black"]
    if valid.empty:
        return pd.DataFrame(columns=columns)
    work = valid.assign(
        score_w=valid["white_score"] * valid["games"],
        draw_w=valid["draw_rate"] * valid["games"],
    )
    out = work.groupby("category").agg(
        games=("games", "sum"),
        score_w=("score_w", "sum"),
        draw_w=("draw_w", "sum"),
    )
    out["white_score"] = out["score_w"] / out["games"]
    out["draw_rate"] = out["draw_w"] / out["games"]
    out["draw"] = out["draw_rate"]
    out["white"] = (out["white_score"] - out["draw_rate"] / 2).clip(lower=0)
    out["black"] = (100 - out["white"] - out["draw"]).clip(lower=0)
    return out[columns].sort_values("games", ascending=False)


def build_summary(frame, results, decades):
    base = frame.groupby("category").agg(
        games=("games", "sum"),
        popularity=("popularity", "mean"),
    )
    if results.empty:
        base["white_score"] = float("nan")
        base["draw_rate"] = float("nan")
    else:
        base = base.join(results[["white_score", "draw_rate"]], how="left")

    popularity_valid = frame.dropna(subset=["popularity"])
    if popularity_valid.empty:
        base["peak"] = None
    else:
        peak_index = popularity_valid.groupby("category")["popularity"].idxmax()
        peak = popularity_valid.loc[peak_index].set_index("category")["decade"]
        base["peak"] = peak.map(lambda d: f"{int(d)}s")

    spark = (
        frame.pivot_table(
            index="category",
            columns="decade",
            values="popularity",
            aggfunc="first",
        )
        .reindex(index=base.index, columns=decades)
        .fillna(0)
    )
    base["trend"] = pd.Series(spark.values.tolist(), index=base.index)

    base = base.sort_values("games", ascending=False).reset_index()
    return base


def build_insights(frame, results, total_games, ordered):
    cards = []

    top_name = ordered[0]
    top_games = float(frame.loc[frame["category"] == top_name, "games"].sum())
    top_share = top_games / total_games * 100 if total_games > 0 else 0
    cards.append(
        kpi(
            "Mais jogada",
            top_name,
            f"{fmt_pct(top_share)} das partidas do recorte ({fmt_int(top_games)})",
            INK,
        )
    )

    pop = frame.dropna(subset=["popularity"]).sort_values("decade")
    trend = pd.DataFrame()
    if not pop.empty:
        trend = pop.groupby("category").agg(
            start=("popularity", "first"),
            end=("popularity", "last"),
            count=("popularity", "size"),
            start_decade=("decade", "first"),
            end_decade=("decade", "last"),
        )
        trend = trend[trend["count"] >= 2].copy()
        trend["delta"] = trend["end"] - trend["start"]

    if not trend.empty and trend["delta"].max() > 0:
        name = trend["delta"].idxmax()
        row = trend.loc[name]
        cards.append(
            kpi(
                "Maior alta de popularidade",
                name,
                f"{fmt_pp(row['delta'])} entre {int(row['start_decade'])}s e {int(row['end_decade'])}s",
                UP,
            )
        )
    else:
        cards.append(
            kpi(
                "Maior alta de popularidade",
                "—",
                "Sem variante em crescimento no recorte",
                UP,
            )
        )

    if not trend.empty and trend["delta"].min() < 0:
        name = trend["delta"].idxmin()
        row = trend.loc[name]
        cards.append(
            kpi(
                "Maior queda de popularidade",
                name,
                f"{fmt_pp(row['delta'])} entre {int(row['start_decade'])}s e {int(row['end_decade'])}s",
                DOWN,
            )
        )
    else:
        cards.append(
            kpi(
                "Maior queda de popularidade",
                "—",
                "Sem variante em queda no recorte",
                DOWN,
            )
        )

    if not results.empty:
        threshold = max(1.0, results["games"].sum() * 0.02)
        eligible = results[results["games"] >= threshold]
        if eligible.empty:
            eligible = results
        name = eligible["white_score"].idxmax()
        row = eligible.loc[name]
        cards.append(
            kpi(
                "Melhor desempenho das brancas",
                name,
                f"Score de {fmt_pct(row['white_score'])} em {fmt_int(row['games'])} partidas",
                SLATE,
            )
        )
    else:
        cards.append(
            kpi(
                "Melhor desempenho das brancas",
                "—",
                "Sem dados de resultado no recorte",
                SLATE,
            )
        )

    return '<div class="kpi-grid">' + "".join(cards) + "</div>"


def line_chart(plot_df, categories, decades, labels, column, short, smooth):
    fig = go.Figure()
    label = short + (" (suavizado)" if smooth else "")
    for category in categories:
        series = (
            plot_df[plot_df["category"] == category]
            .set_index("decade")
            .reindex(decades)
        )
        values = series[column]
        if smooth:
            values = (
                values.rolling(3, center=True, min_periods=1)
                .mean()
                .where(series[column].notna())
            )
        fig.add_trace(
            go.Scatter(
                x=labels,
                y=values.tolist(),
                name=category,
                mode="lines+markers",
                connectgaps=False,
                line=dict(color=COLOR_MAP[category], width=2.8),
                marker=dict(
                    size=8,
                    color=COLOR_MAP[category],
                    line=dict(width=1.5, color="#FFFFFF"),
                ),
                customdata=series["games"].fillna(0).tolist(),
                hovertemplate=(
                    "<b>%{fullData.name}</b><br>"
                    "Década: %{x}<br>"
                    + label
                    + ": %{y:.1f}%<br>"
                    "Partidas: %{customdata:,.0f}"
                    "<extra></extra>"
                ),
            )
        )

    layout = base_layout(600)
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
            categoryarray=labels,
            showgrid=False,
            zeroline=False,
            linecolor=AXIS_LINE,
            ticks="outside",
        ),
        yaxis=dict(
            title=short,
            ticksuffix="%",
            gridcolor=GRID,
            zeroline=False,
        ),
    )
    fig.update_layout(**layout)

    if column == "white_score":
        values = plot_df[column].dropna()
        fig.update_yaxes(range=[min(values.min(), 50) - 3, max(values.max(), 50) + 3])
        fig.add_hline(
            y=50,
            line_dash="dot",
            line_color="rgba(16,24,40,0.5)",
            annotation_text="Equilíbrio (50%)",
            annotation_position="top left",
            annotation_font=dict(color=MUTED, size=12),
        )
    else:
        fig.update_yaxes(rangemode="tozero")
    return fig


def heatmap_chart(plot_df, categories, decades, labels, column, short):
    value_grid = plot_df.pivot_table(
        index="category", columns="decade", values=column, aggfunc="first"
    ).reindex(index=categories, columns=decades)
    games_grid = (
        plot_df.pivot_table(
            index="category", columns="decade", values="games", aggfunc="first"
        )
        .reindex(index=categories, columns=decades)
        .fillna(0)
    )
    fig = go.Figure(
        go.Heatmap(
            z=value_grid.values,
            x=labels,
            y=categories,
            customdata=games_grid.values,
            colorscale=[[0, "#EAF0F7"], [0.5, "#6F93BD"], [1, "#12284B"]],
            xgap=3,
            ygap=3,
            hoverongaps=False,
            texttemplate="%{z:.1f}",
            textfont=dict(size=12),
            colorbar=dict(
                title=dict(text=short),
                ticksuffix="%",
                outlinewidth=0,
            ),
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Década: %{x}<br>"
                + short
                + ": %{z:.1f}%<br>"
                "Partidas: %{customdata:,.0f}"
                "<extra></extra>"
            ),
        )
    )
    layout = base_layout(max(360, 48 * len(categories) + 140))
    layout.update(
        xaxis=dict(title="Década", type="category", showgrid=False),
        yaxis=dict(autorange="reversed", showgrid=False, title=""),
    )
    fig.update_layout(**layout)
    return fig


def area_chart(frame, categories, decades, labels, min_games):
    masked = frame.copy()
    masked["popularity"] = masked["popularity"].where(masked["games"] >= min_games)
    fig = go.Figure()
    for category in categories:
        series = (
            masked[masked["category"] == category]
            .set_index("decade")
            .reindex(decades)
        )
        fig.add_trace(
            go.Scatter(
                x=labels,
                y=series["popularity"].fillna(0).tolist(),
                name=category,
                mode="lines",
                stackgroup="one",
                groupnorm="percent",
                line=dict(width=1, color=COLOR_MAP[category]),
                hovertemplate=(
                    "<b>%{fullData.name}</b><br>"
                    "Década: %{x}<br>"
                    "Popularidade: %{y:.1f}%"
                    "<extra></extra>"
                ),
            )
        )
    layout = base_layout(600)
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
            categoryarray=labels,
            showgrid=False,
            linecolor=AXIS_LINE,
            ticks="outside",
        ),
        yaxis=dict(
            title="Participação entre as variantes selecionadas",
            ticksuffix="%",
            range=[0, 100],
            gridcolor=GRID,
        ),
    )
    fig.update_layout(**layout)
    return fig


def ranking_chart(frame, column, short):
    data = frame.dropna(subset=[column]).sort_values(column, ascending=False)
    fig = go.Figure(
        go.Bar(
            y=data["category"].tolist(),
            x=data[column].tolist(),
            orientation="h",
            marker=dict(color=[COLOR_MAP[c] for c in data["category"]]),
            customdata=data["games"].tolist(),
            texttemplate="%{x:.1f}%",
            textposition="outside",
            cliponaxis=False,
            hovertemplate=(
                "<b>%{y}</b><br>"
                + short
                + ": %{x:.1f}%<br>"
                "Partidas: %{customdata:,.0f}"
                "<extra></extra>"
            ),
        )
    )
    layout = base_layout(max(320, 46 * len(data) + 110))
    layout.update(
        bargap=0.3,
        xaxis=dict(
            range=[0, float(data[column].max()) * 1.2],
            ticksuffix="%",
            gridcolor=GRID,
            zeroline=False,
            title=short,
        ),
        yaxis=dict(autorange="reversed", showgrid=False, title=""),
    )
    fig.update_layout(**layout)
    if column == "white_score":
        fig.add_vline(x=50, line_dash="dot", line_color="rgba(16,24,40,0.5)")
    return fig


def bubble_chart(frame):
    data = frame.dropna(subset=["popularity", "white_score"])
    data = data[data["games"] > 0]
    sizeref = 2.0 * float(data["games"].max()) / (60.0**2)
    fig = go.Figure(
        go.Scatter(
            x=data["popularity"].tolist(),
            y=data["white_score"].tolist(),
            mode="markers+text" if len(data) <= 10 else "markers",
            text=data["category"].tolist() if len(data) <= 10 else None,
            textposition="top center",
            textfont=dict(size=11, color=INK),
            marker=dict(
                size=data["games"].tolist(),
                sizemode="area",
                sizeref=sizeref,
                sizemin=9,
                color=[COLOR_MAP[c] for c in data["category"]],
                opacity=0.88,
                line=dict(width=1.5, color="#FFFFFF"),
            ),
            customdata=data[["category", "games"]].values.tolist(),
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                "Popularidade: %{x:.1f}%<br>"
                "Score das brancas: %{y:.1f}%<br>"
                "Partidas: %{customdata[1]:,.0f}"
                "<extra></extra>"
            ),
        )
    )
    low = min(float(data["white_score"].min()), 50) - 4
    high = max(float(data["white_score"].max()), 50) + 4
    layout = base_layout(460)
    layout.update(
        showlegend=False,
        xaxis=dict(
            title="Popularidade",
            ticksuffix="%",
            rangemode="tozero",
            gridcolor=GRID,
            zeroline=False,
        ),
        yaxis=dict(
            title="Score das brancas",
            ticksuffix="%",
            range=[low, high],
            gridcolor=GRID,
            zeroline=False,
        ),
    )
    fig.update_layout(**layout)
    fig.add_hline(y=50, line_dash="dot", line_color="rgba(16,24,40,0.5)")
    return fig


RESULT_STYLES = [
    ("white", "Vitórias das brancas", "#EEF1F6", INK),
    ("draw", "Empates", "#9AA7B8", INK),
    ("black", "Vitórias das pretas", INK, "#FFFFFF"),
]


def results_bar_chart(results):
    fig = go.Figure()
    for key, label, color, text_color in RESULT_STYLES:
        fig.add_trace(
            go.Bar(
                y=results.index.tolist(),
                x=results[key].tolist(),
                name=label,
                orientation="h",
                marker=dict(color=color, line=dict(width=1, color=INK)),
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
    layout = base_layout(max(340, 52 * len(results) + 150))
    layout.update(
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
    fig.update_layout(**layout)
    return fig


def results_timeline_chart(frame, labels):
    data = frame.sort_values("decade")
    draw = data["draw_rate"]
    white = (data["white_score"] - draw / 2).clip(lower=0)
    black = (100 - white - draw).clip(lower=0)
    x_values = [f"{int(d)}s" for d in data["decade"]]
    fig = go.Figure()
    for (key, label, color, text_color), values in zip(
        RESULT_STYLES, [white, draw, black]
    ):
        fig.add_trace(
            go.Bar(
                x=x_values,
                y=values.tolist(),
                name=label,
                marker=dict(color=color, line=dict(width=1, color=INK)),
                texttemplate="%{y:.0f}%",
                textposition="inside",
                insidetextanchor="middle",
                textfont=dict(color=text_color, size=12),
                customdata=data["games"].tolist(),
                hovertemplate=(
                    "<b>%{x}</b><br>"
                    + label
                    + ": %{y:.1f}%<br>"
                    "Partidas: %{customdata:,.0f}"
                    "<extra></extra>"
                ),
            )
        )
    layout = base_layout(430)
    layout.update(
        barmode="stack",
        bargap=0.25,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            bgcolor="rgba(0,0,0,0)",
        ),
        xaxis=dict(
            title="Década",
            type="category",
            categoryorder="array",
            categoryarray=labels,
            showgrid=False,
            linecolor=AXIS_LINE,
        ),
        yaxis=dict(
            range=[0, 100],
            ticksuffix="%",
            gridcolor=GRID,
            title="Participação nos resultados",
        ),
    )
    fig.update_layout(**layout)
    return fig


@st.cache_data(show_spinner="Carregando dados…")
def load_raw(path):
    con = duckdb.connect()
    try:
        return con.execute("SELECT * FROM read_parquet(?)", [path]).df()
    finally:
        con.close()


@st.cache_data(show_spinner=False)
def prepare(raw):
    frame = raw[REQUIRED_COLUMNS].copy()
    frame["decade"] = pd.to_numeric(frame["decade"], errors="coerce")
    for column in ["games"] + PERCENT_COLUMNS:
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
    frame = frame.dropna(subset=["decade", "category", "analysis"])
    frame["decade"] = frame["decade"].astype(int)
    frame["category"] = frame["category"].astype(str)
    frame["analysis"] = frame["analysis"].astype(str)
    frame["games"] = frame["games"].fillna(0)
    for column in PERCENT_COLUMNS:
        if frame[column].notna().any() and frame[column].max() <= 1.0:
            frame[column] = frame[column] * 100
    frame = frame.drop_duplicates(subset=["analysis", "category", "decade"])
    return frame.reset_index(drop=True)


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

analysis_ids = sorted(df["analysis"].unique())

st.sidebar.markdown(
    '<div class="side-title">Painel de controle</div>'
    '<div class="side-note">Defina o recorte e todos os gráficos se atualizam.</div>',
    unsafe_allow_html=True,
)

selected_analysis = st.sidebar.selectbox(
    "Tema da análise",
    analysis_ids,
    format_func=analysis_label,
    key="analysis",
)

analysis_df = df[df["analysis"] == selected_analysis].copy()
available_decades = sorted(analysis_df["decade"].unique())

if not available_decades:
    st.warning("Não há dados para este tema.")
    st.stop()

if len(available_decades) > 1:
    selected_period = st.sidebar.select_slider(
        "Período histórico",
        options=available_decades,
        value=(available_decades[0], available_decades[-1]),
        format_func=lambda x: f"{x}s",
        key=f"period_{selected_analysis}",
    )
else:
    selected_period = (available_decades[0], available_decades[0])
    st.sidebar.caption(f"Período disponível: {available_decades[0]}s")

overall_totals = (
    analysis_df.groupby("category")["games"].sum().sort_values(ascending=False)
)
opening_options = list(overall_totals.index)

openings_key = f"openings_{selected_analysis}"
if openings_key not in st.session_state:
    st.session_state[openings_key] = opening_options[:DEFAULT_VISIBLE_OPENINGS]

selected_openings = st.sidebar.multiselect(
    "Variantes comparadas",
    options=opening_options,
    key=openings_key,
    help="As opções estão ordenadas da mais jogada para a menos jogada.",
    placeholder="Escolha uma ou mais variantes",
)

quick_cols = st.sidebar.columns(3)
with quick_cols[0]:
    st.button(
        "Top 5",
        on_click=set_openings,
        args=(openings_key, opening_options[:5]),
        width="stretch",
        key="quick_top5",
    )
with quick_cols[1]:
    st.button(
        "Top 10",
        on_click=set_openings,
        args=(openings_key, opening_options[:10]),
        width="stretch",
        key="quick_top10",
    )
with quick_cols[2]:
    st.button(
        "Todas",
        on_click=set_openings,
        args=(openings_key, opening_options),
        width="stretch",
        key="quick_all",
    )

metric_names = list(METRICS.keys())
selected_metric = st.sidebar.radio(
    "O que comparar",
    metric_names,
    captions=[METRICS[name]["caption"] for name in metric_names],
    key="metric",
)

min_games = st.sidebar.select_slider(
    "Mínimo de partidas por década",
    options=MIN_GAMES_OPTIONS,
    format_func=fmt_min_games,
    key="min_games",
    help="Esconde pontos baseados em poucas partidas, que costumam oscilar muito.",
)

st.sidebar.button(
    "Restaurar filtros",
    on_click=reset_filters,
    width="stretch",
    key="reset_filters",
)

st.sidebar.caption("Os valores são agregados por década e variante.")

metric_column = METRICS[selected_metric]["column"]
metric_short = METRICS[selected_metric]["short"]
metric_description = METRICS[selected_metric]["description"]

if not selected_openings:
    st.info("Escolha ao menos uma variante no painel lateral para visualizar os gráficos.")
    st.stop()

period_df = analysis_df[
    analysis_df["decade"].between(selected_period[0], selected_period[1])
    & analysis_df["category"].isin(selected_openings)
].copy()

if period_df.empty:
    st.warning("Nenhum dado encontrado para os filtros escolhidos.")
    st.stop()

period_totals = (
    period_df.groupby("category")["games"].sum().sort_values(ascending=False)
)
ordered_categories = list(period_totals.index)
decades = list(range(int(selected_period[0]), int(selected_period[1]) + 1, 10))
decade_labels = [f"{d}s" for d in decades]

plot_df = period_df.copy()
plot_df[metric_column] = plot_df[metric_column].where(plot_df["games"] >= min_games)
has_values = plot_df[metric_column].notna().any()

total_games = int(period_df["games"].sum())
results_all = weighted_results(period_df)

hero_html = (
    '<div class="hero">'
    '<div class="hero-brand">♟ Chess Opening Observatory'
    "<span>Partidas presenciais, 1850–2026</span></div>"
    f'<div class="hero-title">{esc(analysis_label(selected_analysis))}</div>'
    f'<div class="hero-text">{esc(ANALYSIS_DESCRIPTIONS.get(selected_analysis, ""))}</div>'
    '<div class="chips">'
    f'<span class="chip"><b>{fmt_int(total_games)}</b> partidas</span>'
    f'<span class="chip"><b>{len(ordered_categories)}</b> variantes</span>'
    f'<span class="chip"><b>{selected_period[0]}s</b> a <b>{selected_period[1]}s</b></span>'
    f'<span class="chip">Métrica: <b>{esc(metric_short)}</b></span>'
    "</div></div>"
)

st.markdown(hero_html, unsafe_allow_html=True)

st.markdown(
    build_insights(period_df, results_all, total_games, ordered_categories),
    unsafe_allow_html=True,
)

tab_trends, tab_focus, tab_results, tab_summary, tab_data, tab_guide = st.tabs(
    [
        "Tendências",
        "Década em foco",
        "Resultados",
        "Resumo",
        "Dados",
        "Guia",
    ]
)

with tab_trends:
    control_left, control_right = st.columns([2.2, 1.4])
    with control_left:
        chart_view = st.radio(
            "Tipo de gráfico",
            CHART_VIEWS,
            horizontal=True,
            key="chart_view",
        )
    with control_right:
        smooth = st.checkbox(
            "Suavizar curvas (média de 3 décadas)",
            key="smooth",
            disabled=chart_view != "Linhas",
        )

    if chart_view == "Participação":
        panel(
            "Como a fatia de cada variante mudou",
            "Cada faixa mostra o peso da variante dentro do grupo selecionado, sempre com base na popularidade. Faixas que crescem ganharam espaço.",
        )
        if len(decades) < 2:
            st.info("Selecione ao menos duas décadas para ver a evolução da participação.")
        else:
            st.plotly_chart(
                area_chart(period_df, ordered_categories, decades, decade_labels, min_games),
                width="stretch",
                config=PLOT_CONFIG,
            )
    else:
        panel(
            f"{metric_short} por década" if chart_view == "Linhas" else f"{metric_short}: variantes e décadas",
            metric_description
            + (
                " Cada linha é uma variante; passe o mouse para ver valor e volume de partidas."
                if chart_view == "Linhas"
                else " Quanto mais escuro o quadrado, maior o valor. Quadrados vazios indicam ausência de dados ou volume abaixo do mínimo."
            ),
        )
        if not has_values:
            st.info(
                "Nenhuma década atinge o mínimo de partidas escolhido. "
                "Reduza o mínimo no painel lateral."
            )
        elif chart_view == "Linhas":
            st.plotly_chart(
                line_chart(
                    plot_df,
                    ordered_categories,
                    decades,
                    decade_labels,
                    metric_column,
                    metric_short,
                    smooth,
                ),
                width="stretch",
                config=PLOT_CONFIG,
            )
        else:
            st.plotly_chart(
                heatmap_chart(
                    plot_df,
                    ordered_categories,
                    decades,
                    decade_labels,
                    metric_column,
                    metric_short,
                ),
                width="stretch",
                config=PLOT_CONFIG,
            )

with tab_focus:
    panel(
        "Um retrato de cada década",
        "Escolha uma década para ver o ranking das variantes e como popularidade e desempenho se relacionam. O tamanho de cada bolha representa o número de partidas.",
    )
    focus_decades = sorted(int(d) for d in period_df["decade"].unique())
    focus_key = f"focus_{selected_analysis}"

    if len(focus_decades) > 1:
        ensure_choice(focus_key, focus_decades)
        focus_decade = st.select_slider(
            "Década em foco",
            options=focus_decades,
            value=focus_decades[-1],
            format_func=lambda x: f"{x}s",
            key=focus_key,
        )
    else:
        focus_decade = focus_decades[0]
        st.caption(f"Década disponível: {focus_decade}s")

    focus_raw = period_df[period_df["decade"] == focus_decade]
    focus_plot = plot_df[plot_df["decade"] == focus_decade]

    focus_cols = st.columns(3)
    focus_cols[0].metric("Partidas na década", fmt_int(focus_raw["games"].sum()))
    focus_cols[1].metric("Variantes com partidas", int((focus_raw["games"] > 0).sum()))
    focus_top = focus_raw.sort_values("games", ascending=False)
    focus_cols[2].metric(
        "Mais jogada na década",
        focus_top["category"].iloc[0] if focus_top["games"].iloc[0] > 0 else "—",
    )

    left_col, right_col = st.columns(2)
    with left_col:
        st.markdown(
            f'<div class="panel-title">Ranking por {esc(metric_short.lower())}</div>',
            unsafe_allow_html=True,
        )
        if focus_plot[metric_column].notna().any():
            st.plotly_chart(
                ranking_chart(focus_plot, metric_column, metric_short),
                width="stretch",
                config=PLOT_CONFIG,
            )
        else:
            st.info("Nenhuma variante atinge o mínimo de partidas nesta década.")
    with right_col:
        st.markdown(
            '<div class="panel-title">Popularidade e desempenho</div>',
            unsafe_allow_html=True,
        )
        bubble_source = focus_raw[focus_raw["games"] >= min_games]
        bubble_valid = bubble_source.dropna(subset=["popularity", "white_score"])
        if bubble_valid[bubble_valid["games"] > 0].empty:
            st.info("Não há dados suficientes para o gráfico de bolhas nesta década.")
        else:
            st.plotly_chart(
                bubble_chart(bubble_source),
                width="stretch",
                config=PLOT_CONFIG,
            )

with tab_results:
    panel(
        "Quem vence em cada variante",
        "Participação de vitórias das brancas, empates e vitórias das pretas em todo o período selecionado, ponderada pelo número de partidas.",
    )
    if results_all.empty:
        st.info("Não há dados de resultados para os filtros escolhidos.")
    else:
        st.plotly_chart(
            results_bar_chart(results_all),
            width="stretch",
            config=PLOT_CONFIG,
        )

        panel(
            "Resultados ao longo do tempo",
            "Escolha uma variante para ver como a divisão entre vitórias e empates mudou a cada década.",
        )
        variant_key = f"variant_{selected_analysis}"
        variant_options = [c for c in ordered_categories if c in results_all.index]
        ensure_choice(variant_key, variant_options)
        selected_variant = st.selectbox(
            "Variante",
            variant_options,
            key=variant_key,
        )
        variant_df = period_df[period_df["category"] == selected_variant]
        variant_df = variant_df.dropna(subset=["white_score", "draw_rate"])
        variant_df = variant_df[
            (variant_df["games"] > 0) & (variant_df["games"] >= min_games)
        ]
        if variant_df.empty:
            st.info("Nenhuma década desta variante atinge o mínimo de partidas escolhido.")
        else:
            st.plotly_chart(
                results_timeline_chart(variant_df, decade_labels),
                width="stretch",
                config=PLOT_CONFIG,
            )

with tab_summary:
    panel(
        "Resumo por variante",
        "Indicadores consolidados para o período e as variantes selecionadas. A coluna de tendência mostra a popularidade em cada década.",
    )
    summary = build_summary(period_df, results_all, decades)
    summary = summary.rename(
        columns={
            "category": "Variante",
            "games": "Partidas",
            "popularity": "Popularidade média",
            "white_score": "Score das brancas",
            "draw_rate": "Taxa de empates",
            "peak": "Auge de popularidade",
            "trend": "Tendência",
        }
    )
    summary = summary[
        [
            "Variante",
            "Partidas",
            "Popularidade média",
            "Tendência",
            "Auge de popularidade",
            "Score das brancas",
            "Taxa de empates",
        ]
    ]
    st.dataframe(
        summary,
        width="stretch",
        hide_index=True,
        column_config={
            "Partidas": st.column_config.NumberColumn(format="%d"),
            "Popularidade média": st.column_config.ProgressColumn(
                format="%.1f%%", min_value=0, max_value=100
            ),
            "Tendência": st.column_config.LineChartColumn(y_min=0),
            "Score das brancas": st.column_config.NumberColumn(format="%.1f%%"),
            "Taxa de empates": st.column_config.NumberColumn(format="%.1f%%"),
        },
    )

with tab_data:
    panel(
        "Base utilizada nesta visualização",
        "Registros agregados por década e variante que alimentam os gráficos, antes de aplicar o mínimo de partidas.",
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

with tab_guide:
    panel(
        "Como usar esta página",
        "Escolha um tema no painel lateral, ajuste o período e as variantes e explore as abas. Os cartões do topo resumem o que mudou no recorte atual.",
    )

    guide_cols = st.columns(3)
    guide_cards = [
        (
            "Popularidade",
            "Percentual de partidas de uma variante em relação ao total de partidas do tema naquela década.",
        ),
        (
            "Score das brancas",
            "Pontuação média das brancas: vitória vale 1 ponto, empate vale 0,5 e derrota vale 0. Acima de 50% indica maior pontuação média das brancas.",
        ),
        (
            "Taxa de empates",
            "Percentual de partidas da variante que terminaram empatadas no período analisado.",
        ),
    ]
    for column, (title, text) in zip(guide_cols, guide_cards):
        with column:
            st.markdown(card(title, text), unsafe_allow_html=True)

    st.markdown("&nbsp;", unsafe_allow_html=True)

    panel(
        "Sobre o projeto",
        "O Chess Opening Observatory transforma um grande conjunto histórico de partidas em indicadores e visualizações que permitem comparar a popularidade das linhas e seus resultados. O recorte temporal contempla partidas entre 1850 e 2026, agrupadas por década.",
    )

    about_cols = st.columns(2)
    with about_cols[0]:
        st.markdown(
            card(
                "Base histórica",
                "O projeto utiliza a Lumbra's Gigabase TrustedIdentity, com mais de 5,5 milhões de partidas presenciais (OTB). Os dados foram processados em lotes e armazenados em arquivos Parquet para permitir análises eficientes.",
            ),
            unsafe_allow_html=True,
        )
    with about_cols[1]:
        st.markdown(
            card(
                "Classificação das variantes",
                "As análises utilizam sequências de lances e referências de aberturas para agrupar partidas em temas comparáveis. Algumas classificações são heurísticas e podem não representar todas as transposições ou linhas possíveis.",
            ),
            unsafe_allow_html=True,
        )

    st.markdown("&nbsp;", unsafe_allow_html=True)

    tech_cols = st.columns(2)
    with tech_cols[0]:
        st.markdown(
            card(
                "Tecnologias",
                "Python para processamento e análise; python-chess para leitura de partidas PGN; DuckDB, Pandas e PyArrow para consulta, transformação e armazenamento; Plotly e Streamlit para as visualizações interativas.",
            ),
            unsafe_allow_html=True,
        )
    with tech_cols[1]:
        st.markdown(
            card(
                "Limitações",
                "A base reúne partidas de diferentes épocas, níveis de força, eventos e fontes, e a cobertura não é uniforme entre décadas. Interprete os resultados como tendências observadas no conjunto de dados, não como retrato completo de todas as partidas jogadas.",
            ),
            unsafe_allow_html=True,
        )

st.divider()
st.caption("Chess Opening Observatory  |  Partidas presenciais (OTB)  |  1850–2026")