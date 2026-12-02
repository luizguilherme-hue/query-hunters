"""Painel do mapa de calor dos sinistros urbanos de Guarulhos.

Executar com:
    py -3.12 -m streamlit run painel.py
"""

from pathlib import Path

import folium
import pandas as pd
import streamlit as st
from folium.plugins import HeatMap
from streamlit_folium import st_folium

BASE = Path(__file__).resolve().parent
EVENTOS = BASE / "saida" / "eventos_mapa.csv"
RANKING = BASE / "saida" / "ranking_vias.csv"

st.set_page_config(page_title="Query Hunters — mapa de calor", layout="wide")
st.title("Onde os sinistros urbanos se concentram em Guarulhos")
st.caption(
    "Query Hunters · Faculdade Impacta de Tecnologia · Infosiga / DETRAN-SP. "
    "Cada ponto do mapa é um sinistro com coordenada original dentro do município."
)


@st.cache_data
def carregar():
    eventos = pd.read_csv(EVENTOS)
    ranking = pd.read_csv(RANKING)
    return eventos, ranking


if not EVENTOS.exists() or not RANKING.exists():
    st.error("Faltam as tabelas do painel. Rode antes: py -3.12 preparar_painel.py")
    st.stop()

eventos, ranking = carregar()

with st.sidebar:
    st.header("Recorte")
    ano = st.selectbox("Ano", ["2024 a 2026", "2024", "2025", "2026"])
    opcoes = ["Todas as vias"] + ranking["logradouro"].tolist()
    via = st.selectbox("Via", opcoes)
    raio = st.slider("Raio da mancha", min_value=8, max_value=24, value=14)
    so_prioritarias = st.checkbox("Só as vias da lista de leitura", value=False)

parte = eventos
if ano != "2024 a 2026":
    parte = parte.loc[parte["ano"].eq(int(ano))]
if via != "Todas as vias":
    parte = parte.loc[parte["logradouro"].eq(via)]
elif so_prioritarias:
    nomes = set(ranking.loc[ranking["prioritaria"].eq(True), "logradouro"])
    parte = parte.loc[parte["logradouro"].isin(nomes)]

col1, col2, col3 = st.columns(3)
col1.metric("Sinistros no mapa", f"{len(parte):,}".replace(",", "."))
col2.metric("Vias nesse recorte", f"{parte['logradouro'].nunique():,}".replace(",", "."))
if via != "Todas as vias":
    linha = ranking.loc[ranking["logradouro"].eq(via)].iloc[0]
    volume = "sem dado público" if pd.isna(linha["vmd"]) else f"{int(linha['vmd']):,}".replace(",", ".")
    col3.metric("Veículos por dia", volume)
else:
    col3.metric("Vias com volume público", str(int(ranking["vmd"].notna().sum())))

if parte.empty:
    st.warning("Essa via não tem sinistro com coordenada original neste recorte.")
else:
    centro = [parte["latitude"].median(), parte["longitude"].median()]
    mapa = folium.Map(location=centro, zoom_start=13 if via != "Todas as vias" else 12, tiles=None)
    folium.TileLayer(
        tiles="https://tile.openstreetmap.org/{z}/{x}/{y}.png",
        attr="OpenStreetMap",
        name="Ruas",
    ).add_to(mapa)
    HeatMap(
        parte[["latitude", "longitude"]].values.tolist(),
        radius=raio,
        blur=18,
        min_opacity=0.35,
    ).add_to(mapa)
    mapa.fit_bounds(
        [
            [parte["latitude"].min(), parte["longitude"].min()],
            [parte["latitude"].max(), parte["longitude"].max()],
        ]
    )
    if via != "Todas as vias":
        folium.CircleMarker(
            location=centro,
            radius=7,
            color="#1B364B",
            fill=True,
            fill_opacity=0.9,
            tooltip=via,
        ).add_to(mapa)
    st_folium(mapa, height=560, width="stretch", returned_objects=[])

st.subheader("Leitura das vias")
tabela = ranking.copy()
if via != "Todas as vias":
    tabela = tabela.loc[tabela["logradouro"].eq(via)]
elif so_prioritarias:
    tabela = tabela.loc[tabela["prioritaria"].eq(True)]
else:
    tabela = tabela.head(20)

tabela = tabela.copy()
tabela["vmd"] = tabela["vmd"].apply(
    lambda valor: "—" if pd.isna(valor) else f"{int(valor):,}".replace(",", ".")
)
tabela["sinistros_por_milhao_2025"] = tabela["sinistros_por_milhao_2025"].apply(
    lambda valor: "—" if pd.isna(valor) else f"{float(valor):.2f}".replace(".", ",")
)
tabela["ano_volume"] = tabela["ano_volume"].apply(lambda valor: "—" if pd.isna(valor) else str(int(valor)))
tabela["fonte_volume"] = tabela["fonte_volume"].fillna("—")
visivel = tabela.rename(
    columns={
        "logradouro": "Via",
        "ocorrencias_2024": "2024",
        "ocorrencias_2025": "2025",
        "ocorrencias_2026": "Jan–set 2026",
        "taxa_2025": "Por mês em 2025",
        "vmd": "Veículos por dia",
        "ano_volume": "Ano do volume",
        "sinistros_por_milhao_2025": "Sinistros por milhão de veículos em 2025",
        "fonte_volume": "Fonte do volume",
    }
)
colunas = [
    "Via",
    "2024",
    "2025",
    "Jan–set 2026",
    "Por mês em 2025",
    "Veículos por dia",
    "Ano do volume",
    "Sinistros por milhão de veículos em 2025",
    "Fonte do volume",
]
st.dataframe(
    visivel[colunas],
    hide_index=True,
    width="stretch",
    column_config={
        "Por mês em 2025": st.column_config.NumberColumn(format="%.2f"),
    },
)

st.caption(
    "A lista de leitura marca a via que teve pelo menos um sinistro por mês em 2025, "
    "já com as grafias parecidas juntas. O volume existe para quatro rodovias com dado público: "
    "Ayrton Senna e Hélio Smidt (ARTESP, 2025) e Presidente Dutra e Fernão Dias (DNIT, 2022). "
    "Avenida municipal não entra nessa conta: a prefeitura não publica a contagem. "
    "Sinistros por milhão de veículos = ocorrências de 2025 divididas pelo volume diário vezes 365, "
    "vezes um milhão. O número da Dutra e o da Fernão Dias usam o volume de 2022, "
    "que é a última tabela aberta do DNIT."
)
