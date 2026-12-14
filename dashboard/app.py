from pathlib import Path

import duckdb
import pandas as pd
import plotly.graph_objects as go
import streamlit as st


ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = ROOT.parent
DATA_CANDIDATES = [
    PROJECT_ROOT / "data" / "aggregated" / "all_analyses.parquet",
    ROOT / "data" / "aggregated" / "all_analyses.parquet",
]
DATA = next((path for path in DATA_CANDIDATES if path.is_file()), DATA_CANDIDATES[0])

st.set_page_config(
    page_title="Home | Chess Opening Observatory",
    page_icon="♟",
    layout="wide",
    initial_sidebar_state="collapsed",
)

TEXT = "#EAF1FB"
MUTED = "#92A6C0"
FONT = "DM Sans, Arial, sans-serif"

PLOT_CFG = {
    "displaylogo": False,
    "responsive": True,
    "modeBarButtonsToRemove": ["lasso2d", "select2d"],
}

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');
    :root { color-scheme: dark; }
    html, body, .stApp {
        background:#070B12;
        color:#EAF1FB;
        font-family:'DM Sans',sans-serif;
        overflow-x:hidden;
    }
    #MainMenu, footer { visibility:hidden; }
    header[data-testid="stHeader"] {
        background:rgba(7,11,18,.92);
        backdrop-filter:blur(10px);
        border-bottom:1px solid #1B2C42;
    }
    [data-testid="stSidebarCollapsedControl"] { display:none; }
    .block-container {
        max-width:1440px;
        padding:4.6rem 1.75rem 3rem;
    }
    h1,h2,h3 { font-family:'Space Grotesk',sans-serif; }
    .hero {
        padding:clamp(1.4rem,3vw,2.3rem);
        border:1px solid #24405E;
        border-radius:20px;
        background:
            radial-gradient(circle at 88% 15%,rgba(101,181,255,.18),transparent 36%),
            linear-gradient(130deg,#0F2136,#0B1422 72%);
    }
    .eyebrow {
        color:#78C3FF;
        font-size:.72rem;
        font-weight:700;
        letter-spacing:.15em;
        text-transform:uppercase;
    }
    .hero h1 {
        color:#F3F8FF;
        font-size:clamp(1.75rem,3.6vw,3rem);
        letter-spacing:-.04em;
        line-height:1.1;
        margin:.6rem 0 .8rem;
    }
    .hero-copy {
        color:#B6C8DF;
        font-size:clamp(.92rem,1.2vw,1.02rem);
        line-height:1.7;
        max-width:780px;
    }
    .stats-row {
        display:grid;
        grid-template-columns:repeat(auto-fit,minmax(210px,1fr));
        gap:14px;
        margin:1.1rem 0 1.6rem;
    }
    .stat-card {
        background:#0E1624;
        border:1px solid #1F324A;
        border-radius:14px;
        padding:1rem 1.15rem;
    }
    .stat-label {
        color:#8FA4C0;
        font-size:.72rem;
        font-weight:700;
        letter-spacing:.08em;
        text-transform:uppercase;
    }
    .stat-value {
        color:#F2F7FF;
        font-family:'Space Grotesk',sans-serif;
        font-size:clamp(1.25rem,1.8vw,1.55rem);
        font-weight:700;
        margin-top:.25rem;
    }
    .stat-sub {
        color:#8FA4C0;
        font-size:.8rem;
        margin-top:.2rem;
    }
    .section-kicker {
        color:#78C3FF;
        font-size:.72rem;
        font-weight:700;
        letter-spacing:.13em;
        text-transform:uppercase;
    }
    .section-title {
        color:#EEF5FF;
        font-family:'Space Grotesk',sans-serif;
        font-size:clamp(1.25rem,2vw,1.55rem);
        font-weight:700;
        margin:.2rem 0 .35rem;
    }
    .section-copy {
        color:#9AB0C9;
        font-size:.92rem;
        line-height:1.65;
        margin-bottom:.9rem;
    }
    .nav-card {
        background:#0E1624;
        border:1px solid #1F324A;
        border-radius:16px 16px 0 0;
        border-bottom:none;
        padding:1.15rem 1.25rem .8rem;
    }
    .nav-card h3 {
        color:#EEF5FF;
        font-size:1.05rem;
        margin:0 0 .45rem;
    }
    .nav-card p {
        color:#A2B6CE;
        font-size:.88rem;
        line-height:1.6;
        margin:0;
    }
    .chart-card {
        background:#0E1624;
        border:1px solid #1F324A;
        border-radius:16px;
        padding:1rem 1.05rem .85rem;
    }
    .chart-title {
        color:#EEF5FF;
        font-family:'Space Grotesk',sans-serif;
        font-size:1.02rem;
        font-weight:700;
        margin:0 0 .2rem;
    }
    .chart-sub {
        color:#8EA3BE;
        font-size:.8rem;
        margin-bottom:.65rem;
    }
    .info-card {
        height:100%;
        background:#0E1624;
        border:1px solid #1F324A;
        border-radius:14px;
        padding:1.05rem 1.15rem;
    }
    .info-card h3 {
        color:#EEF5FF;
        font-size:.98rem;
        margin:0 0 .45rem;
    }
    .info-card p {
        color:#A2B6CE;
        font-size:.86rem;
        line-height:1.6;
        margin:0;
    }
    div[data-testid="stPlotlyChart"] {
        background:#0A111C;
        border:1px solid #1C2D43;
        border-radius:12px;
        padding:4px;
    }
    div[data-testid="stPageLink"] a {
        border-radius:0 0 14px 14px;
        border:1px solid #294566;
        background:#132338;
        color:#E8F3FF;
        font-weight:600;
        padding:.6rem 1rem;
    }
    div[data-testid="stPageLink"] a:hover {
        border-color:#78C3FF;
        background:#1B3350;
        color:#FFFFFF;
    }
    hr { border-color:#1B2C42; margin:1.75rem 0; }
    @media(max-width:768px) {
        .block-container { padding:4.3rem 1rem 2.2rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner="Carregando indicadores históricos...")
def load_data(path, modified):
    con = duckdb.connect()
    try:
        return con.execute("SELECT * FROM read_parquet(?)", [path]).df()
    finally:
        con.close()


def render_e4_vs_d4_chart(frame):
    first_move = frame[
        (frame["analysis"] == "01_first_move")
        & (frame["category"].isin(["1.e4", "1.d4"]))
    ].copy()

    if first_move.empty:
        st.info("Não foram encontrados registros de 1.e4 e 1.d4 na análise de primeiros lances.")
        return

    first_move["decade"] = pd.to_numeric(first_move["decade"], errors="coerce")
    first_move["games"] = pd.to_numeric(first_move["games"], errors="coerce")
    first_move["popularity"] = pd.to_numeric(first_move["popularity"], errors="coerce")
    first_move = first_move.dropna(subset=["decade", "popularity"]).sort_values("decade")

    if first_move["popularity"].notna().any() and first_move["popularity"].max() <= 1.0:
        first_move["popularity"] = first_move["popularity"] * 100

    fig = go.Figure()
    palette = {"1.e4": "#65B5FF", "1.d4": "#F4BD61"}

    for move in ["1.e4", "1.d4"]:
        series = first_move[first_move["category"] == move]
        if series.empty:
            continue
        fig.add_trace(
            go.Scatter(
                x=[f"{int(value)}s" for value in series["decade"]],
                y=series["popularity"],
                name=move,
                mode="lines+markers",
                line=dict(color=palette[move], width=2.8),
                marker=dict(size=6),
                customdata=series["games"].fillna(0),
                hovertemplate=(
                    "<b>%{fullData.name}</b><br>"
                    "Década: %{x}<br>"
                    "Popularidade: %{y:.1f}%<br>"
                    "Partidas: %{customdata:,.0f}<extra></extra>"
                ),
            )
        )

    fig.update_layout(
        template="plotly_dark",
        height=330,
        hovermode="x unified",
        plot_bgcolor="#0A111C",
        paper_bgcolor="#0A111C",
        font=dict(family=FONT, size=12, color=TEXT),
        margin=dict(l=20, r=16, t=28, b=24),
        legend=dict(orientation="h", y=1.14, x=0, bgcolor="rgba(0,0,0,0)"),
        xaxis=dict(title="Década", showgrid=False, type="category"),
        yaxis=dict(
            title="Popularidade (%)",
            ticksuffix="%",
            rangemode="tozero",
            gridcolor="rgba(143,163,190,.14)",
        ),
    )
    st.plotly_chart(fig, use_container_width=True, config=PLOT_CFG)


def render_games_by_decade_chart(frame):
    base_theme = frame[frame["analysis"] == "01_first_move"].copy()
    if base_theme.empty:
        base_theme = frame.copy()

    base_theme["decade"] = pd.to_numeric(base_theme["decade"], errors="coerce")
    base_theme["games"] = pd.to_numeric(base_theme["games"], errors="coerce")
    base_theme = base_theme.dropna(subset=["decade", "games"])

    if base_theme.empty:
        st.info("Não há dados de quantidade de partidas por década na base.")
        return

    by_decade = (
        base_theme.groupby("decade", as_index=False)["games"]
        .sum()
        .sort_values("decade")
    )

    fig = go.Figure(
        go.Bar(
            x=[f"{int(value)}s" for value in by_decade["decade"]],
            y=by_decade["games"],
            marker=dict(color="#42C99A", line=dict(width=0)),
            hovertemplate="Década: %{x}<br>Partidas: %{y:,.0f}<extra></extra>",
        )
    )

    fig.update_layout(
        template="plotly_dark",
        height=330,
        plot_bgcolor="#0A111C",
        paper_bgcolor="#0A111C",
        font=dict(family=FONT, size=12, color=TEXT),
        margin=dict(l=20, r=16, t=28, b=24),
        xaxis=dict(title="Década", showgrid=False, type="category"),
        yaxis=dict(
            title="Partidas",
            rangemode="tozero",
            gridcolor="rgba(143,163,190,.14)",
        ),
    )
    st.plotly_chart(fig, use_container_width=True, config=PLOT_CFG)


def render_home():
    st.markdown(
        """
        <section class="hero">
            <div class="eyebrow">Chess Opening Observatory · 1850—2026</div>
            <h1>A história do xadrez<br>vista pelas suas aberturas.</h1>
            <div class="hero-copy">
                Um observatório estatístico para explorar como as escolhas de abertura,
                as respostas dos jogadores e os resultados das partidas mudaram ao longo
                de mais de um século de xadrez competitivo.
            </div>
        </section>

        <div class="stats-row">
            <div class="stat-card">
                <div class="stat-label">Perspectiva histórica</div>
                <div class="stat-value">1850–2026</div>
                <div class="stat-sub">Partidas agrupadas por década</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">Análise de aberturas</div>
                <div class="stat-value">10 estudos</div>
                <div class="stat-sub">Primeiros lances, defesas e variantes</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">Análise de jogadores</div>
                <div class="stat-value">16 campeões</div>
                <div class="stat-sub">Repertório e desempenho por idade</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="section-kicker">Explore o observatório</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Duas formas de investigar a história</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-copy">Comece pela evolução coletiva das aberturas ou investigue como os grandes campeões construíram seus repertórios ao longo da carreira.</div>',
        unsafe_allow_html=True,
    )

    nav1, nav2 = st.columns(2, gap="large")
    with nav1:
        st.markdown(
            '<div class="nav-card"><h3>01 · Análise de aberturas</h3>'
            '<p>Compare a popularidade das primeiras jogadas, as respostas a 1.e4 e 1.d4, '
            'variantes específicas, desempenho das brancas e taxa de empates em diferentes décadas.</p></div>',
            unsafe_allow_html=True,
        )
        st.page_link(
            "pages/1_Opening_Analysis.py",
            label="Explorar aberturas",
            icon="♟",
            use_container_width=True,
        )
    with nav2:
        st.markdown(
            '<div class="nav-card"><h3>02 · Análise de jogadores</h3>'
            '<p>Explore as escolhas de cada campeão por idade, separando repertório de brancas '
            'e de pretas, compare jogadores e acompanhe métricas ano a ano.</p></div>',
            unsafe_allow_html=True,
        )
        st.page_link(
            "pages/2_Player_Analysis.py",
            label="Explorar jogadores",
            icon="🏆",
            use_container_width=True,
        )

    st.divider()
    st.markdown('<div class="section-kicker">Panorama da base</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Duelos clássicos e volume histórico</div>', unsafe_allow_html=True)

    if DATA.exists():
        try:
            raw = load_data(str(DATA), DATA.stat().st_mtime_ns)
            required = {"analysis", "decade", "category", "games", "popularity"}
            if required.issubset(raw.columns):
                g1, g2 = st.columns(2, gap="large")
                with g1:
                    st.markdown('<div class="chart-card"><div class="chart-title">1.e4 ou 1.d4 ao longo do tempo?</div><div class="chart-sub">Participação histórica de 1.e4 e 1.d4 na análise de primeiros lances.</div>', unsafe_allow_html=True)
                    render_e4_vs_d4_chart(raw)
                    st.markdown("</div>", unsafe_allow_html=True)
                with g2:
                    st.markdown('<div class="chart-card"><div class="chart-title">Quantidade de partidas por década</div><div class="chart-sub">Volume de partidas classificadas em cada década na base agregada.</div>', unsafe_allow_html=True)
                    render_games_by_decade_chart(raw)
                    st.markdown("</div>", unsafe_allow_html=True)
            else:
                st.info("A base agregada não contém todas as colunas necessárias para os gráficos.")
        except Exception as error:
            st.warning(f"Não foi possível carregar os gráficos da Home: {error}")
    else:
        st.info(f"Base agregada não encontrada em: {DATA}")

    st.divider()
    st.markdown('<div class="section-kicker">Sobre a pesquisa</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Estatística para compreender a evolução do jogo</div>', unsafe_allow_html=True)

    about_cols = st.columns(3, gap="medium")
    about_items = [
        ("Popularidade", "Mede a frequência relativa de uma jogada ou variante dentro do tema analisado em cada década."),
        ("Desempenho", "O score das brancas atribui 1 ponto à vitória, 0,5 ao empate e 0 à derrota. A taxa de empates é apresentada separadamente."),
        ("Contexto histórico", "As tendências refletem as partidas disponíveis na base. A cobertura varia entre períodos, eventos e fontes."),
    ]
    for col, (title, description) in zip(about_cols, about_items):
        with col:
            st.markdown(
                f'<div class="info-card"><h3>{title}</h3><p>{description}</p></div>',
                unsafe_allow_html=True,
            )

    st.markdown("")
    st.caption(
        "Chess Opening Observatory · Base de partidas presenciais (OTB) · "
        "Análises históricas por década e análises individuais de campeões mundiais."
    )


pages = [
    st.Page(render_home, title="Home", icon="🏠", default=True),
    st.Page("pages/1_Opening_Analysis.py", title="Análise de Aberturas", icon="♟"),
    st.Page("pages/2_Player_Analysis.py", title="Análise de Jogadores", icon="🏆"),
]

current_page = st.navigation(pages, position="top")
current_page.run()