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
    page_title="Chess Opening Observatory",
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
    header[data-testid="stHeader"] { background:rgba(8,13,23,.88); }
    .block-container { max-width:1500px; padding:1.6rem 2rem 3rem; }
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
    return f"{int(value):,}".replace(",", ".")


def render_example_chart(frame):
    first_move = frame[
        (frame["analysis"] == "01_first_move")
        & (frame["category"].isin(["1.e4", "1.d4"]))
    ].copy()

    if first_move.empty:
        st.info("O gráfico de exemplo não está disponível: não foram encontrados registros de 1.e4 e 1.d4 na análise de primeiros lances.")
        return

    first_move["decade"] = pd.to_numeric(first_move["decade"], errors="coerce")
    first_move["games"] = pd.to_numeric(first_move["games"], errors="coerce")
    first_move["popularity"] = pd.to_numeric(first_move["popularity"], errors="coerce")
    first_move = first_move.dropna(subset=["decade", "popularity"])
    first_move = first_move.sort_values("decade")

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
                marker=dict(size=8),
                customdata=series["games"],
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
        height=390,
        hovermode="x unified",
        plot_bgcolor="#101927",
        paper_bgcolor="#101927",
        font=dict(family=FONT, color=TEXT),
        margin=dict(l=25, r=25, t=25, b=25),
        legend=dict(orientation="h", y=1.12, x=0),
        xaxis=dict(title="Década", showgrid=False, type="category"),
        yaxis=dict(title="Popularidade (%)", ticksuffix="%", rangemode="tozero",
                   gridcolor="rgba(143,163,190,.14)"),
    )
    st.plotly_chart(fig, use_container_width=True, config={"displaylogo": False})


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
    st.page_link("pages/1_Opening_Analysis.py", label="Explorar aberturas", icon="♟", use_container_width=True)
with nav2:
    st.markdown(
        '<div class="info-card"><h3>02 · Análise de jogadores</h3>'
        '<p>Explore as escolhas de cada campeão por idade, separando repertório de brancas '
        'e de pretas, compare jogadores e acompanhe métricas ano a ano.</p></div>',
        unsafe_allow_html=True,
    )
    st.page_link("pages/2_Player_Analysis.py", label="Explorar jogadores", icon="♜", use_container_width=True)

st.divider()
left, right = st.columns([1.05, 1.4], gap="large")
with left:
    st.markdown('<div class="section-kicker">Um exemplo da análise</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">1.e4 ou 1.d4?</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-copy">O gráfico mostra a participação histórica das duas primeiras jogadas mais tradicionais. '
        'A popularidade é calculada dentro do conjunto de partidas classificadas na análise de primeiros lances. '
        'Passe o cursor sobre os pontos para consultar o percentual e o número de partidas.</div>',
        unsafe_allow_html=True,
    )
with right:
    if DATA.exists():
        try:
            raw = load_data(str(DATA), DATA.stat().st_mtime_ns)
            required = {"analysis", "decade", "category", "games", "popularity"}
            if required.issubset(raw.columns):
                render_example_chart(raw)
            else:
                st.info("A base agregada não contém todas as colunas necessárias para o gráfico.")
        except Exception as error:
            st.warning(f"Não foi possível carregar o gráfico de exemplo: {error}")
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