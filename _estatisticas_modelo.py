"""Estatísticas e gráficos extras para adequar o relatório ao modelo."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from preparacao_dados import padronizar_logradouro

BASE = Path(r"D:\CRISP-DM")
SAIDA = BASE / "saida"
ARQUIVOS = [BASE / f"sinistros_{mes:02d}-2026.csv" for mes in range(1, 10)]

QTD = [
    "qtd_pedestre", "qtd_bicicleta", "qtd_motocicleta", "qtd_automovel",
    "qtd_onibus", "qtd_caminhao", "qtd_veic_outros", "qtd_veic_nao_disponivel",
    "qtd_gravidade_fatal", "qtd_gravidade_grave", "qtd_gravidade_leve",
    "qtd_gravidade_ileso", "qtd_gravidade_nao_disponivel",
]


def iqr_limites(serie):
    q1 = serie.quantile(0.25)
    q3 = serie.quantile(0.75)
    iqr = q3 - q1
    return q1, q3, q1 - 1.5 * iqr, q3 + 1.5 * iqr


def main():
    frames = []
    for arquivo in ARQUIVOS:
        parte = pd.read_csv(arquivo, sep=";", encoding="latin-1", dtype=str)
        parte.columns = parte.columns.str.strip()
        frames.append(parte)
    bruto = pd.concat(frames, ignore_index=True)
    mun = bruto["municipio"].str.strip().str.upper().eq("GUARULHOS")
    via = bruto["tipo_via"].str.strip().str.upper().eq("VIAS URBANAS")
    df = bruto.loc[mun & via].copy()
    for col in QTD:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)
    df["hora"] = pd.to_datetime(df["hora_sinistro"].str.strip(), format="%H:%M", errors="coerce").dt.hour
    df["data"] = pd.to_datetime(df["data_sinistro"].str.strip(), format="%d/%m/%Y", errors="coerce")
    nomes, _ = padronizar_logradouro(df["logradouro"])
    df["logradouro_pad"] = nomes
    df["vitimas"] = df["qtd_gravidade_fatal"] + df["qtd_gravidade_grave"] + df["qtd_gravidade_leve"]
    df["fim_de_semana"] = df["dia_da_semana"].isin(["Sábado", "Domingo"]).astype(int)

    linhas = [f"colunas={bruto.shape[1]}", f"n={len(df)}", f"hora_nula={int(df['hora'].isna().sum())}"]
    linhas.append("HORA")
    for hora, qtd in df["hora"].value_counts().sort_index().items():
        linhas.append(f"  {int(hora)}|{int(qtd)}")
    linhas.append("TURNO")
    for k, v in df["turno"].str.strip().value_counts().items():
        linhas.append(f"  {k}|{int(v)}")
    linhas.append("TIPO_REG")
    for k, v in df["tipo_registro"].str.strip().value_counts().items():
        linhas.append(f"  {k}|{int(v)}")

    contagem = df["logradouro_pad"].value_counts()
    q1, q3, lo, hi = iqr_limites(contagem)
    fora = contagem[contagem > hi]
    linhas.append(
        f"LOG q1={q1:.2f} q3={q3:.2f} iqr={q3-q1:.2f} lim_sup={hi:.2f} "
        f"mediana={contagem.median():.1f} media={contagem.mean():.2f} "
        f"acima={len(fora)} max={int(contagem.max())}"
    )
    linhas.append("LOG ACIMA")
    for nome, qtd in fora.sort_values(ascending=False).items():
        linhas.append(f"  {int(qtd)}|{nome}")

    for col in ["qtd_motocicleta", "qtd_automovel", "qtd_pedestre", "vitimas", "qtd_gravidade_fatal"]:
        q1, q3, lo, hi = iqr_limites(df[col])
        n = int((df[col] > hi).sum())
        linhas.append(
            f"{col} q1={q1:.1f} q3={q3:.1f} lim_sup={hi:.1f} acima={n} "
            f"max={int(df[col].max())} media={df[col].mean():.3f}"
        )

    num = pd.to_numeric(df["numero_logradouro"], errors="coerce")
    q1, q3, lo, hi = iqr_limites(num.dropna())
    linhas.append(
        f"numero q1={q1:.0f} q3={q3:.0f} lim_sup={hi:.0f} "
        f"acima={int((num > hi).sum())} max={num.max()} nulos={int(num.isna().sum())}"
    )

    corr_cols = [
        "hora", "fim_de_semana", "qtd_pedestre", "qtd_motocicleta",
        "qtd_automovel", "vitimas", "qtd_gravidade_fatal",
    ]
    corr = df[corr_cols].corr(numeric_only=True)
    linhas.append("CORR")
    linhas.append(corr.round(2).to_string())

    # pico hours
    linhas.append(f"hora_6_8={int(df['hora'].between(6, 8).sum())}")
    linhas.append(f"hora_17_19={int(df['hora'].between(17, 19).sum())}")
    linhas.append(f"notificacao_sem_vitima={int(((df['tipo_registro'].str.strip()=='NOTIFICACAO') & (df['vitimas']==0)).sum())}")
    linhas.append(f"fatal_registros={int((df['qtd_gravidade_fatal']>0).sum())}")
    linhas.append(f"com_moto={int((df['qtd_motocicleta']>0).sum())}")
    linhas.append(f"com_auto={int((df['qtd_automovel']>0).sum())}")
    linhas.append(f"com_pedestre={int((df['qtd_pedestre']>0).sum())}")
    linhas.append(f"com_bike={int((df['qtd_bicicleta']>0).sum())}")
    linhas.append(f"moto_e_fatal={int(((df['qtd_motocicleta']>0) & (df['qtd_gravidade_fatal']>0)).sum())}")
    linhas.append(f"ped_e_fatal={int(((df['qtd_pedestre']>0) & (df['qtd_gravidade_fatal']>0)).sum())}")

    # missing key fields
    for col in ["latitude", "longitude", "tp_sinistro_primario", "tipo_local", "hora_sinistro", "turno"]:
        vazio = df[col].fillna("").str.strip().eq("")
        linhas.append(f"vazio {col}={int(vazio.sum())}")

    (SAIDA / "_stats_modelo.txt").write_text("\n".join(linhas), encoding="utf-8")

    sns.set_theme(style="whitegrid", font="DejaVu Sans")
    plt.rcParams.update({
        "axes.titlesize": 13, "axes.titleweight": "bold", "axes.labelsize": 11,
        "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
    })
    cor = "#2F5D8C"

    ordem_meses = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set"]
    contagem_mes = df["data"].dt.month.value_counts().sort_index()
    meses = [ordem_meses[int(m) - 1] for m in contagem_mes.index]
    valores = [int(v) for v in contagem_mes.values]
    fig, ax = plt.subplots(figsize=(10, 4.8))
    sns.lineplot(x=meses, y=valores, marker="o", color=cor, linewidth=2.2, ax=ax)
    for x, y in zip(meses, valores):
        ax.text(x, y + 4, str(y), ha="center", va="bottom", fontsize=9)
    ax.set_ylim(0, max(valores) * 1.18)
    ax.set_ylabel("Número de ocorrências")
    ax.set_xlabel("")
    ax.set_title("Série mensal de ocorrências\nVias urbanas de Guarulhos · janeiro a setembro de 2026")
    sns.despine(ax=ax)
    fig.tight_layout()
    fig.savefig(SAIDA / "grafico_serie_mensal.png", dpi=200)
    plt.close(fig)

    horas = df["hora"].value_counts().sort_index()
    fig, ax = plt.subplots(figsize=(10, 4.8))
    sns.barplot(x=horas.index.astype(int), y=horas.values, color=cor, ax=ax)
    ax.set_xlabel("Hora do dia")
    ax.set_ylabel("Número de ocorrências")
    ax.set_title("Distribuição das ocorrências por hora\nVias urbanas de Guarulhos · janeiro a setembro de 2026")
    sns.despine(ax=ax)
    fig.tight_layout()
    fig.savefig(SAIDA / "grafico_hora.png", dpi=200)
    plt.close(fig)

    rotulos = {
        "hora": "Hora",
        "fim_de_semana": "Fim de semana",
        "qtd_pedestre": "Pedestre",
        "qtd_motocicleta": "Motocicleta",
        "qtd_automovel": "Automóvel",
        "vitimas": "Vítimas",
        "qtd_gravidade_fatal": "Fatais",
    }
    matriz = corr.rename(index=rotulos, columns=rotulos)
    fig, ax = plt.subplots(figsize=(8.2, 6.6))
    sns.heatmap(matriz, annot=True, fmt=".2f", cmap="Blues", vmin=-0.4, vmax=1, ax=ax, square=True)
    ax.set_title("Correlação entre variáveis do recorte urbano\nGuarulhos · janeiro a setembro de 2026")
    fig.tight_layout()
    fig.savefig(SAIDA / "grafico_correlacao.png", dpi=200)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 4.8))
    sns.boxplot(x=contagem.values, color=cor, ax=ax)
    ax.set_xlabel("Ocorrências por logradouro")
    ax.set_title("Dispersão do volume por logradouro\nVias urbanas de Guarulhos · janeiro a setembro de 2026")
    sns.despine(ax=ax)
    fig.tight_layout()
    fig.savefig(SAIDA / "grafico_boxplot_logradouro.png", dpi=200)
    plt.close(fig)
    print("ok")


if __name__ == "__main__":
    main()
