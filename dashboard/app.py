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

BG = "#080D17"
PANEL = "#101B2B"
BORDER = "#263B55"
BLUE = "#65B5FF"
TEXT = "#EAF1FB"
MUTED = "#91A4BD"
FONT = "DM Sans, Arial, sans-serif"

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');
    :root { color-scheme: dark; }
    .stApp { background:#080D17; color:#EAF1FB; font-family:'DM Sans',sans-serif; }
    #MainMenu, footer { visibility:hidden; }
    header[data-testid="stHeader"] {
        background:rgba(8,13,23,.94);
        border-bottom:1px solid #1E3148;
    }
    [data-testid="stSidebarCollapsedControl"] { display:none; }
    .block-container { max-width:1500px; padding:1.35rem 2rem 3rem; }
    h1,h2,h3 { font-family:'Space Grotesk',sans-serif; }
    .hero { padding:2.1rem 2.2rem; border:1px solid #294968; border-radius:22px;
            background:radial-gradient(circle at 85% 15%,rgba(65,143,205,.22),transparent 34%),
                       linear-gradient(125deg,#10243A,#0D1726 72%); }
    .eyebrow { color:#78C3FF; font-size:.72rem; font-weight:700; letter-spacing:.16em; text-transform:uppercase; }
    .hero h1 { color:#F2F7FF; font-size:clamp(2rem,4vw,3.25rem); letter-spacing:-.05em; line-height:1.08; margin:.65rem 0 .9rem; }
    .hero-copy { color:#B7C9DE; font-size:1.02rem; line-height:1.75; max-width:850px; }
    .section-kicker { color:#78C3FF; font-size:.72rem; font-weight:700; letter-spacing:.13em; text-transform:uppercase; }
    .section-title { color:#EEF5FF; font-family:'Space Grotesk',sans-serif; font-size:1.45rem; font-weight:700; margin:.25rem 0 .45rem; }
    .section-copy { color:#9FB2C9; line-height:1.7; }
    .info-card { height:100%; background:#101B2B; border:1px solid #263B55; border-radius:16px; padding:1.15rem 1.2rem; }
    .info-card h3 { color:#EAF2FC; font-size:1.03rem; margin:0 0 .55rem; }
    .info-card p { color:#A6B8CE; font-size:.88rem; line-height:1.65; margin:0; }
    .stat-card { background:#101B2B; border:1px solid #263B55; border-radius:14px; padding:1rem 1.1rem; }
    .stat-label { color:#91A8C4; font-size:.72rem; font-weight:700; letter-spacing:.08em; text-transform:uppercase; }
    .stat-value { color:#F0F6FF; font-family:'Space Grotesk',sans-serif; font-size:1.45rem; font-weight:700; margin-top:.3rem; }
    div[data-testid="stPlotlyChart"] { background:#0E1827; border:1px solid #263B55; border-radius:16px; padding:5px; }
    .stButton button { border-radius:10px; min-height:2.8rem; font-weight:700; }
    hr { border-color:#263B55; }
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


def format_int(value):
    return f"{int(round(value)):,}".replace(",", ".")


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
                line=dict(color=palette[move], width=3),
                marker=dict(size=7),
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
        height=350,
        hovermode="x unified",
        plot_bgcolor="#101927",
        paper_bgcolor="#101927",
        font=dict(family=FONT, color=TEXT),
        margin=dict(l=25, r=20, t=25, b=25),
        legend=dict(orientation="h", y=1.14, x=0),
        xaxis=dict(title="Década", showgrid=False, type="category"),
        yaxis=dict(
            title="Popularidade (%)",
            ticksuffix="%",
            rangemode="tozero",
            gridcolor="rgba(143,163,190,.14)",
        ),
    )
    st.plotly_chart(fig, use_container_width=True, config={"displaylogo": False})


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
            hovertemplate=(
                "Década: %{x}<br>"
                "Partidas: %{y:,.0f}<extra></extra>"
            ),
        )
    )

    fig.update_layout(
        template="plotly_dark",
        height=350,
        plot_bgcolor="#101927",
        paper_bgcolor="#101927",
        font=dict(family=FONT, color=TEXT),
        margin=dict(l=25, r=20, t=25, b=25),
        xaxis=dict(title="Década", showgrid=False, type="category"),
        yaxis=dict(
            title="Partidas",
            rangemode="tozero",
            gridcolor="rgba(143,163,190,.14)",
        ),
    )
    st.plotly_chart(fig, use_container_width=True, config={"displaylogo": False})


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
        """,
        unsafe_allow_html=True,
    )

    st.markdown("")
    metric_cols = st.columns(3)
    for col, label, value, detail in [
        (metric_cols[0], "Perspectiva histórica", "1850–2026", "Partidas agrupadas por década"),
        (metric_cols[1], "Análise de aberturas", "10 estudos", "Primeiros lances, defesas e variantes"),
        (metric_cols[2], "Análise de jogadores", "16 campeões", "Repertório e desempenho por idade"),
    ]:
        with col:
            st.markdown(
                f'<div class="stat-card"><div class="stat-label">{label}</div>'
                f'<div class="stat-value">{value}</div><div style="color:{MUTED};font-size:.8rem;margin-top:.25rem">{detail}</div></div>',
                unsafe_allow_html=True,
            )

    st.markdown("")
    st.markdown('<div class="section-kicker">Explore o observatório</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Duas formas de investigar a história</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-copy">Comece pela evolução coletiva das aberturas ou investigue como os grandes campeões construíram seus repertórios ao longo da carreira.</div>',
        unsafe_allow_html=True,
    )

    nav1, nav2 = st.columns(2, gap="large")
    with nav1:
        st.markdown(
            '<div class="info-card"><h3>01 · Análise de aberturas</h3>'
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
            '<div class="info-card"><h3>02 · Análise de jogadores</h3>'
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
                    st.markdown('<div class="panel-title" style="font-size:1.05rem;font-weight:700;margin-bottom:.2rem">1.e4 ou 1.d4 ao longo do tempo?</div>', unsafe_allow_html=True)
                    st.caption("Participação histórica de 1.e4 e 1.d4 na análise de primeiros lances.")
                    render_e4_vs_d4_chart(raw)
                with g2:
                    st.markdown('<div class="panel-title" style="font-size:1.05rem;font-weight:700;margin-bottom:.2rem">Quantidade de partidas por década</div>', unsafe_allow_html=True)
                    st.caption("Volume de partidas classificadas em cada década na base agregada.")
                    render_games_by_decade_chart(raw)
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