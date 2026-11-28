"""
Análise exploratória inicial (EDA) — vias urbanas de Guarulhos.

Projeto: Previsão de zonas de risco de acidentes em vias urbanas de Guarulhos/SP
Fonte: Infosiga-SP, arquivos sinistros_01-2026.csv a sinistros_09-2026.csv

Executar com:
    py eda_inicial.py
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from preparacao_dados import padronizar_logradouro

BASE_DIR = Path(__file__).resolve().parent
PASTA_SAIDA = BASE_DIR / "saida"
ARQUIVOS = [BASE_DIR / f"sinistros_{mes:02d}-2026.csv" for mes in range(1, 10)]

ORDEM_DIAS = [
    "Segunda-feira",
    "Terça-feira",
    "Quarta-feira",
    "Quinta-feira",
    "Sexta-feira",
    "Sábado",
    "Domingo",
]

COR_BARRA = "#2F5D8C"
COR_DESTAQUE = "#C65D3B"


def carregar() -> pd.DataFrame:
    frames = []
    for arquivo in ARQUIVOS:
        parte = pd.read_csv(arquivo, sep=";", encoding="latin-1", dtype=str)
        parte.columns = parte.columns.str.strip()
        frames.append(parte)
    return pd.concat(frames, ignore_index=True)


def filtrar_escopo(bruto: pd.DataFrame) -> pd.DataFrame:
    municipio = bruto["municipio"].str.strip().str.upper()
    tipo_via = bruto["tipo_via"].str.strip().str.upper()
    return bruto.loc[(municipio == "GUARULHOS") & (tipo_via == "VIAS URBANAS")].copy()


def ocorrencias_por_dia(df: pd.DataFrame) -> pd.DataFrame:
    contagem = df["dia_da_semana"].value_counts().reindex(ORDEM_DIAS)
    tabela = contagem.rename_axis("dia_da_semana").reset_index(name="ocorrencias")
    tabela["percentual"] = tabela["ocorrencias"] / tabela["ocorrencias"].sum() * 100
    return tabela


def ranking_logradouros(df: pd.DataFrame) -> pd.DataFrame:
    nomes, _ = padronizar_logradouro(df["logradouro"])
    tabela = (
        nomes.value_counts()
        .rename_axis("logradouro")
        .reset_index(name="ocorrencias")
        .sort_values(["ocorrencias", "logradouro"], ascending=[False, True])
        .reset_index(drop=True)
    )
    tabela["percentual"] = tabela["ocorrencias"] / len(df) * 100
    return tabela


def _estilo() -> None:
    sns.set_theme(style="whitegrid", font="DejaVu Sans")
    plt.rcParams.update(
        {
            "axes.titlesize": 13,
            "axes.titleweight": "bold",
            "axes.labelsize": 11,
            "xtick.labelsize": 10,
            "ytick.labelsize": 9,
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "savefig.facecolor": "white",
        }
    )


def grafico_dia_semana(tabela: pd.DataFrame, destino: Path) -> None:
    cores = [COR_DESTAQUE if dia == "Sábado" else COR_BARRA for dia in tabela["dia_da_semana"]]
    fig, ax = plt.subplots(figsize=(10, 5.6))
    sns.barplot(
        data=tabela,
        x="dia_da_semana",
        y="ocorrencias",
        hue="dia_da_semana",
        palette=cores,
        legend=False,
        ax=ax,
        order=ORDEM_DIAS,
    )
    teto = tabela["ocorrencias"].max() * 1.14
    ax.set_ylim(0, teto)
    for barra, valor, pct in zip(ax.patches, tabela["ocorrencias"], tabela["percentual"], strict=True):
        ax.text(
            barra.get_x() + barra.get_width() / 2,
            barra.get_height() + teto * 0.015,
            f"{int(valor)}\n({pct:.1f}%)".replace(".", ","),
            ha="center",
            va="bottom",
            fontsize=9,
            color="#1F2A37",
        )
    ax.set_title("Distribuição de ocorrências por dia da semana\nVias urbanas de Guarulhos · janeiro a setembro de 2026")
    ax.set_xlabel("")
    ax.set_ylabel("Número de ocorrências")
    ax.tick_params(axis="x", rotation=20)
    for rotulo in ax.get_xticklabels():
        rotulo.set_ha("right")
    sns.despine(ax=ax, left=False, bottom=False)
    fig.tight_layout()
    fig.savefig(destino, dpi=200)
    plt.close(fig)


def rotulo_logradouro(nome: str) -> str:
    particulas = {"de", "da", "do", "das", "dos", "e"}
    palavras = []
    for indice, parte in enumerate(nome.split()):
        texto = parte.capitalize()
        if indice and texto.casefold() in particulas:
            texto = texto.casefold()
        palavras.append(texto)
    return " ".join(palavras)


def grafico_top_logradouros(ranking: pd.DataFrame, destino: Path, total: int) -> None:
    top = ranking.head(10).copy()
    top["rotulo"] = top["logradouro"].map(rotulo_logradouro)
    fig, ax = plt.subplots(figsize=(11, 6.4))
    sns.barplot(
        data=top,
        x="ocorrencias",
        y="rotulo",
        hue="rotulo",
        palette=[COR_BARRA] * len(top),
        legend=False,
        ax=ax,
    )
    limite = top["ocorrencias"].max() * 1.12
    ax.set_xlim(0, limite)
    for barra, valor in zip(ax.patches, top["ocorrencias"], strict=True):
        ax.text(
            barra.get_width() + limite * 0.01,
            barra.get_y() + barra.get_height() / 2,
            str(int(valor)),
            va="center",
            ha="left",
            fontsize=9,
            color="#1F2A37",
        )
    ax.set_title("Dez logradouros com mais ocorrências\nVias urbanas de Guarulhos · janeiro a setembro de 2026")
    ax.set_xlabel("Número de ocorrências")
    ax.set_ylabel("")
    sns.despine(ax=ax, left=False, bottom=False)
    fig.tight_layout()
    fig.savefig(destino, dpi=200)
    plt.close(fig)


def main() -> None:
    PASTA_SAIDA.mkdir(exist_ok=True)
    _estilo()

    bruto = carregar()
    df = filtrar_escopo(bruto)
    dias = ocorrencias_por_dia(df)
    ranking = ranking_logradouros(df)

    arquivo_dia = PASTA_SAIDA / "grafico_dia_semana.png"
    arquivo_top = PASTA_SAIDA / "grafico_top10_logradouros.png"
    grafico_dia_semana(dias, arquivo_dia)
    grafico_top_logradouros(ranking, arquivo_top, len(df))

    print(f"Arquivos lidos: {len(ARQUIVOS)}")
    print(f"Registros concatenados: {len(bruto)}")
    print(f"Guarulhos + vias urbanas: {len(df)}")
    print(f"Logradouros distintos no ranking: {len(ranking)}")
    print()
    print(dias.to_string(index=False))
    print()
    print(ranking.head(10).to_string(index=False))
    print()
    print(f"Grafico 1: {arquivo_dia}")
    print(f"Grafico 2: {arquivo_top}")


if __name__ == "__main__":
    main()
