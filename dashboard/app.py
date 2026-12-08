
from pathlib import Path

import duckdb
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "aggregated" / "all_analyses.parquet"

st.set_page_config(
    page_title="Chess Opening Observatory",
    page_icon="♟",
    layout="wide",
)

st.title("Chess Opening Observatory")
st.caption("Historical analysis of chess openings — 1850–2026")

if not DATA.exists():
    st.error(f"Arquivo não encontrado: {DATA}")
    st.stop()

@st.cache_data
def load_data(path):
    con = duckdb.connect()
    return con.execute(
        "SELECT * FROM read_parquet(?)",
        [str(path)]
    ).df()

df = load_data(DATA)

# Detecta as colunas disponíveis no arquivo agregado.
required = {"analysis", "decade", "category"}
if not required.issubset(df.columns):
    st.error(
        "O formato do Parquet não corresponde ao esperado. "
        f"Colunas encontradas: {', '.join(df.columns)}"
    )
    st.stop()

st.sidebar.header("Filtros")

analyses = sorted(df["analysis"].dropna().unique())
selected_analysis = st.sidebar.selectbox(
    "Análise",
    analyses
)

filtered = df[df["analysis"] == selected_analysis].copy()

decades = sorted(filtered["decade"].dropna().unique())
selected_decades = st.sidebar.select_slider(
    "Período",
    options=decades,
    value=(decades[0], decades[-1])
)

filtered = filtered[
    filtered["decade"].between(
        selected_decades[0],
        selected_decades[1]
    )
]

metric_columns = {
    "Popularidade": "popularity",
    "Desempenho das brancas": "white_score",
    "Taxa de empates": "draw_rate",
}

available_metrics = {
    label: column
    for label, column in metric_columns.items()
    if column in filtered.columns
}

if not available_metrics:
    st.error("Nenhuma coluna de métrica esperada foi encontrada.")
    st.stop()

selected_metric = st.sidebar.selectbox(
    "Métrica",
    list(available_metrics)
)

metric = available_metrics[selected_metric]

total_games = (
    filtered.groupby("decade")["games"].sum()
    if "games" in filtered.columns
    else None
)

col1, col2, col3 = st.columns(3)

col1.metric("Análise selecionada", selected_analysis)

if "games" in filtered.columns:
    col2.metric(
        "Partidas consideradas",
        f"{int(filtered['games'].sum()):,}".replace(",", ".")
    )

col3.metric("Categorias", filtered["category"].nunique())

st.divider()

fig = px.line(
    filtered,
    x="decade",
    y=metric,
    color="category",
    markers=True,
    title=selected_metric,
    labels={
        "decade": "Década",
        metric: selected_metric,
        "category": "Categoria",
    },
)

fig.update_layout(
    hovermode="x unified",
    legend_title="Categoria",
    xaxis=dict(type="category"),
)

st.plotly_chart(fig, use_container_width=True)

st.subheader("Dados da análise")
st.dataframe(
    filtered.sort_values(["decade", "category"]),
    use_container_width=True,
    hide_index=True,
)

st.download_button(
    "Baixar dados filtrados (CSV)",
    data=filtered.to_csv(index=False).encode("utf-8"),
    file_name=f"{selected_analysis}.csv",
    mime="text/csv",
)
