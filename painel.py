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

def montar_tabela(base_ranking):
    recorte = base_ranking.copy()
    if via != "Todas as vias":
        recorte = recorte.loc[recorte["logradouro"].eq(via)]
    elif so_prioritarias:
        recorte = recorte.loc[recorte["prioritaria"].eq(True)]
    else:
        recorte = recorte.head(20)
    recorte = recorte.copy()
    recorte["vmd"] = recorte["vmd"].apply(
        lambda valor: "—" if pd.isna(valor) else f"{int(valor):,}".replace(",", ".")
    )
    recorte["sinistros_por_milhao_2025"] = recorte["sinistros_por_milhao_2025"].apply(
        lambda valor: "—" if pd.isna(valor) else f"{float(valor):.2f}".replace(".", ",")
    )
    recorte["ano_volume"] = recorte["ano_volume"].apply(
        lambda valor: "—" if pd.isna(valor) else str(int(valor))
    )
    recorte["fonte_volume"] = recorte["fonte_volume"].fillna("—")
    return recorte.rename(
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
    ).reset_index(drop=True)


def via_clicada(visivel):
    estado = st.session_state.get("leitura")
    if not estado:
        return None
    linhas = estado["selection"]["rows"]
    if not linhas:
        return None
    indice = linhas[0]
    if indice >= len(visivel):
        return None
    return visivel.iloc[indice]["Via"]


if st.session_state.pop("limpar_via", False):
    st.session_state["leitura"] = {"selection": {"rows": [], "columns": [], "cells": []}}

tabela_clique = montar_tabela(ranking)
foco = None if via != "Todas as vias" else via_clicada(tabela_clique)
rua = via if via != "Todas as vias" else foco

parte = eventos
if ano != "2024 a 2026":
    parte = parte.loc[parte["ano"].eq(int(ano))]
if rua:
    parte = parte.loc[parte["logradouro"].eq(rua)]
elif so_prioritarias:
    nomes = set(ranking.loc[ranking["prioritaria"].eq(True), "logradouro"])
    parte = parte.loc[parte["logradouro"].isin(nomes)]

col1, col2, col3 = st.columns(3)
col1.metric("Sinistros no mapa", f"{len(parte):,}".replace(",", "."))
col2.metric("Vias nesse recorte", f"{parte['logradouro'].nunique():,}".replace(",", "."))
if rua:
    linha = ranking.loc[ranking["logradouro"].eq(rua)].iloc[0]
    volume = "sem dado público" if pd.isna(linha["vmd"]) else f"{int(linha['vmd']):,}".replace(",", ".")
    col3.metric("Veículos por dia", volume)
else:
    col3.metric("Vias com volume público", str(int(ranking["vmd"].notna().sum())))

if parte.empty:
    st.warning("Essa via não tem sinistro com coordenada original neste recorte.")
else:
    centro = [parte["latitude"].median(), parte["longitude"].median()]
    mapa = folium.Map(location=centro, zoom_start=13 if rua else 12, tiles=None)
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
    lat0, lat1 = float(parte["latitude"].min()), float(parte["latitude"].max())
    lon0, lon1 = float(parte["longitude"].min()), float(parte["longitude"].max())
    folga_lat = max((lat1 - lat0) * 0.25, 0.008)
    folga_lon = max((lon1 - lon0) * 0.25, 0.008)
    mapa.fit_bounds([[lat0 - folga_lat, lon0 - folga_lon], [lat1 + folga_lat, lon1 + folga_lon]])
    if rua:
        folium.CircleMarker(
            location=centro,
            radius=7,
            color="#1B364B",
            fill=True,
            fill_opacity=0.9,
            tooltip=rua,
        ).add_to(mapa)
    st_folium(
        mapa,
        height=560,
        width="stretch",
        returned_objects=[],
        key=f"mapa-{rua or 'cidade'}-{ano}",
    )
    if rua:
        st.caption(f"Mapa aproximado em {rua}.")

st.subheader("Leitura das vias")
st.caption("Clique numa via para o mapa de cima aproximar os sinistros dela.")
if foco and st.button("Voltar ao mapa da cidade"):
    st.session_state["limpar_via"] = True
    st.rerun()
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
    tabela_clique[colunas],
    hide_index=True,
    width="stretch",
    on_select="rerun",
    selection_mode="single-row",
    key="leitura",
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
