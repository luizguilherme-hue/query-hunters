"""
Fases 3 a 5 do CRISP-DM — preparação da base completa, treino e avaliação.

Unidade de análise: logradouro padronizado das vias urbanas de Guarulhos.
O alvo não está pronto no CSV. Ele é construído assim:

- atributos de 2024 preveem a taxa mensal de 2025;
- o mesmo modelo, sem novo treino, recebe atributos de 2025
  e é avaliado na taxa de janeiro a setembro de 2026.

Alta concentração = pelo menos 1 ocorrência por mês na janela seguinte
(12 ou mais em 2025; 9 ou mais em janeiro–setembro de 2026).

Executar com:
    py modelagem.py
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

from preparacao_dados import preparar

BASE = Path(__file__).resolve().parent
SAIDA = BASE / "saida"
ARQUIVOS = [
    BASE / f"sinistros_{mes:02d}-{ano}.csv"
    for ano in (2024, 2025)
    for mes in range(1, 13)
] + [BASE / f"sinistros_{mes:02d}-2026.csv" for mes in range(1, 10)]

# Pelo menos uma ocorrência por mês na janela seguinte.
LIMIAR_TAXA = 1.0

ATRIBUTOS = [
    "taxa_mensal",
    "cobertura_meses",
    "prop_fim_semana",
    "prop_noite",
    "prop_pico",
    "prop_moto",
    "prop_auto",
    "prop_pedestre",
    "prop_bicicleta",
    "prop_onibus",
    "prop_fatal",
    "prop_grave",
    "prop_vitima",
    "prop_notificacao",
    "prop_colisao",
    "prop_atropelamento",
    "prop_coord",
]


def carregar_recorte() -> tuple[pd.DataFrame, int]:
    frames = []
    for arquivo in ARQUIVOS:
        parte = pd.read_csv(arquivo, sep=";", encoding="latin-1", dtype=str)
        parte.columns = parte.columns.str.strip()
        frames.append(parte)
    bruto = pd.concat(frames, ignore_index=True)
    municipio = bruto["municipio"].str.strip().str.upper()
    tipo_via = bruto["tipo_via"].str.strip().str.upper()
    recorte = bruto.loc[(municipio == "GUARULHOS") & (tipo_via == "VIAS URBANAS")].copy()
    preparado, prefixos = preparar(recorte)
    preparado["ano"] = preparado["data_hora"].dt.year
    preparado["mes"] = preparado["data_hora"].dt.month
    preparado["ano_mes"] = preparado["data_hora"].dt.to_period("M").astype(str)
    return preparado, len(bruto), prefixos


def agregar(df: pd.DataFrame, ano_ini: int, mes_ini: int, ano_fim: int, mes_fim: int) -> pd.DataFrame:
    inicio = pd.Timestamp(year=ano_ini, month=mes_ini, day=1)
    if mes_fim == 12:
        fim = pd.Timestamp(year=ano_fim + 1, month=1, day=1)
    else:
        fim = pd.Timestamp(year=ano_fim, month=mes_fim + 1, day=1)
    meses = (ano_fim - ano_ini) * 12 + (mes_fim - mes_ini) + 1
    parte = df.loc[df["data_hora"].ge(inicio) & df["data_hora"].lt(fim)].copy()
    if parte.empty:
        vazio = pd.DataFrame(columns=["logradouro", *ATRIBUTOS, "ocorrencias"])
        return vazio.set_index("logradouro")

    parte = parte.loc[parte["logradouro_padronizado"].notna()]
    parte["noite"] = parte["turno"].str.strip().str.lower().eq("noite").astype(int)
    parte["pico"] = parte["hora"].between(6, 8) | parte["hora"].between(17, 19)
    parte["pico"] = parte["pico"].astype(int)
    parte["colisao"] = parte["tp_sinistro_primario"].str.strip().str.upper().eq("COLISAO").astype(int)
    parte["atropelamento"] = (
        parte["tp_sinistro_primario"].str.strip().str.upper().eq("ATROPELAMENTO").astype(int)
    )
    parte["notificacao"] = parte["tipo_registro"].str.strip().str.upper().eq("NOTIFICACAO").astype(int)
    parte["tem_onibus"] = parte["qtd_onibus"].gt(0).astype(int)
    parte["tem_fatal"] = parte["qtd_gravidade_fatal"].gt(0).astype(int)
    parte["tem_grave"] = parte["qtd_gravidade_grave"].gt(0).astype(int)

    grupo = parte.groupby("logradouro_padronizado", dropna=True)
    tabela = pd.DataFrame(
        {
            "ocorrencias": grupo.size(),
            "meses_ativos": grupo["ano_mes"].nunique(),
            "prop_fim_semana": grupo["fim_de_semana"].mean(),
            "prop_noite": grupo["noite"].mean(),
            "prop_pico": grupo["pico"].mean(),
            "prop_moto": grupo["tem_motocicleta"].mean(),
            "prop_auto": grupo["tem_automovel"].mean(),
            "prop_pedestre": grupo["tem_pedestre"].mean(),
            "prop_bicicleta": grupo["tem_bicicleta"].mean(),
            "prop_onibus": grupo["tem_onibus"].mean(),
            "prop_fatal": grupo["tem_fatal"].mean(),
            "prop_grave": grupo["tem_grave"].mean(),
            "prop_vitima": grupo["houve_vitima"].mean(),
            "prop_notificacao": grupo["notificacao"].mean(),
            "prop_colisao": grupo["colisao"].mean(),
            "prop_atropelamento": grupo["atropelamento"].mean(),
            "prop_coord": grupo["coord_valida"].mean(),
        }
    )
    tabela["taxa_mensal"] = tabela["ocorrencias"] / meses
    tabela["cobertura_meses"] = tabela["meses_ativos"] / meses
    tabela.index.name = "logradouro"
    return tabela


def montar_xy(
    atributos: pd.DataFrame, futuro: pd.DataFrame, meses_futuro: int
) -> tuple[pd.DataFrame, pd.Series, float]:
    limiar = LIMIAR_TAXA
    nomes = sorted(set(atributos.index) | set(futuro.index))
    x = atributos.reindex(nomes)
    x[ATRIBUTOS] = x[ATRIBUTOS].fillna(0.0)
    x["ocorrencias"] = x["ocorrencias"].fillna(0)
    taxa_futura = futuro["ocorrencias"].reindex(nomes).fillna(0) / meses_futuro
    y = (taxa_futura >= limiar).astype(int)
    y.name = "alta_concentracao"
    x = x[ATRIBUTOS]
    return x, y, limiar


def metricas(y_true, y_pred, y_score) -> dict[str, float]:
    resultado = {
        "acuracia": accuracy_score(y_true, y_pred),
        "precisao": precision_score(y_true, y_pred, zero_division=0),
        "recall": recall_score(y_true, y_pred, zero_division=0),
        "f1": f1_score(y_true, y_pred, zero_division=0),
    }
    try:
        resultado["auc"] = float(roc_auc_score(y_true, y_score))
    except ValueError:
        resultado["auc"] = float("nan")
    return resultado


def avaliar_baseline_maioria(y_true: pd.Series) -> dict[str, float]:
    pred = np.zeros(len(y_true), dtype=int)
    score = np.full(len(y_true), float(y_true.mean()))
    return metricas(y_true, pred, score)


def avaliar_persistencia(x: pd.DataFrame, y_true: pd.Series, limiar: float) -> dict[str, float]:
    pred = (x["taxa_mensal"] >= limiar).astype(int).to_numpy()
    score = x["taxa_mensal"].to_numpy()
    return metricas(y_true, pred, score)


def grade_modelos() -> dict[str, tuple]:
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    arvore = DecisionTreeClassifier(class_weight="balanced", random_state=42)
    logistica = Pipeline(
        [
            ("escala", StandardScaler()),
            (
                "modelo",
                LogisticRegression(
                    class_weight="balanced",
                    max_iter=1000,
                    random_state=42,
                ),
            ),
        ]
    )
    floresta = RandomForestClassifier(
        n_estimators=300,
        class_weight="balanced",
        random_state=42,
        n_jobs=1,
    )
    return {
        "Árvore de decisão": (
            arvore,
            {"max_depth": [2, 3, 4, 6], "min_samples_leaf": [5, 10, 20]},
            cv,
        ),
        "Regressão logística": (
            logistica,
            {"modelo__C": [0.1, 1.0, 10.0]},
            cv,
        ),
        "Random forest": (
            floresta,
            {"max_depth": [3, 5, 8, None], "min_samples_leaf": [3, 5, 10]},
            cv,
        ),
    }


def ajustar(nome, estimador, grade, cv, x, y):
    busca = GridSearchCV(
        estimador,
        grade,
        scoring="f1",
        cv=cv,
        n_jobs=1,
        refit=True,
    )
    busca.fit(x, y)
    return busca


def prever(modelo, x: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    pred = modelo.predict(x)
    if hasattr(modelo, "predict_proba"):
        score = modelo.predict_proba(x)[:, 1]
    else:
        score = modelo.decision_function(x)
    return pred, score


def importancia(modelo) -> pd.Series | None:
    estimador = modelo.best_estimator_
    if isinstance(estimador, Pipeline):
        coef = np.abs(estimador.named_steps["modelo"].coef_[0])
        return pd.Series(coef, index=ATRIBUTOS).sort_values(ascending=False)
    if hasattr(estimador, "feature_importances_"):
        return pd.Series(estimador.feature_importances_, index=ATRIBUTOS).sort_values(ascending=False)
    return None


def grafico_serie_longa(df: pd.DataFrame, caminho: Path) -> None:
    serie = (
        df.groupby(df["data_hora"].dt.to_period("M"))
        .size()
        .rename_axis("mes")
        .reset_index(name="ocorrencias")
    )
    serie["rotulo"] = serie["mes"].astype(str)
    fig, ax = plt.subplots(figsize=(10.4, 4.2))
    ax.plot(serie["rotulo"], serie["ocorrencias"], color="#2F5D8C", linewidth=1.8)
    ax.set_ylabel("Ocorrências")
    ax.set_xlabel("")
    posicoes = list(range(0, len(serie), 2))
    ax.set_xticks(posicoes)
    ax.set_xticklabels(serie["rotulo"].iloc[posicoes], rotation=45, ha="right")
    ax.set_ylim(0, max(serie["ocorrencias"].max() * 1.15, 1))
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    fig.savefig(caminho, dpi=140)
    plt.close(fig)


def grafico_f1(linhas: list[tuple[str, float, float]], caminho: Path) -> None:
    nomes = [nome for nome, _, _ in linhas]
    treino = [valor for _, valor, _ in linhas]
    teste = [valor for _, _, valor in linhas]
    posicao = np.arange(len(nomes))
    largura = 0.36
    fig, ax = plt.subplots(figsize=(9.2, 4.6))
    ax.bar(posicao - largura / 2, treino, largura, label="F1 na janela de treino", color="#2F5D8C")
    ax.bar(posicao + largura / 2, teste, largura, label="F1 em 2026 (jan–set)", color="#C65D3B")
    ax.set_xticks(posicao)
    ax.set_xticklabels(nomes, rotation=15, ha="right")
    ax.set_ylim(0, 1)
    ax.set_ylabel("F1 da classe de alta concentração")
    ax.legend(frameon=False)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    fig.savefig(caminho, dpi=140)
    plt.close(fig)


def grafico_matriz(matriz: np.ndarray, caminho: Path, titulo: str) -> None:
    fig, ax = plt.subplots(figsize=(5.2, 4.4))
    imagem = ax.imshow(matriz, cmap="Blues")
    fig.colorbar(imagem, ax=ax, fraction=0.046)
    rotulos = ["Não prioritário", "Alta concentração"]
    ax.set_xticks([0, 1], rotulos)
    ax.set_yticks([0, 1], rotulos)
    ax.set_xlabel("Previsto")
    ax.set_ylabel("Observado em 2026")
    ax.set_title(titulo)
    for i in range(2):
        for j in range(2):
            ax.text(j, i, str(int(matriz[i, j])), ha="center", va="center", color="black", fontsize=14)
    fig.tight_layout()
    fig.savefig(caminho, dpi=140)
    plt.close(fig)


def fmt(valor: float) -> str:
    if valor != valor:
        return "—"
    return f"{valor:.3f}"


def main() -> None:
    SAIDA.mkdir(exist_ok=True)
    df, bruto_n, prefixos = carregar_recorte()

    attr_treino = agregar(df, 2024, 1, 2024, 12)
    fut_treino = agregar(df, 2025, 1, 2025, 12)
    x_treino, y_treino, limiar_treino = montar_xy(attr_treino, fut_treino, 12)

    attr_teste = agregar(df, 2025, 1, 2025, 12)
    fut_teste = agregar(df, 2026, 1, 2026, 9)
    x_teste, y_teste, limiar_teste = montar_xy(attr_teste, fut_teste, 9)

    linhas = [
        "MODELAGEM — VIAS URBANAS DE GUARULHOS",
        f"Registros estaduais nos arquivos: {bruto_n}",
        f"Recorte urbano de Guarulhos: {len(df)}",
        f"Id repetido no recorte: {int(df['id_sinistro'].duplicated().sum())}",
        f"Logradouros no recorte: {df['logradouro_padronizado'].nunique(dropna=True)}",
        f"Sem coordenada valida: {int(df['coord_valida'].eq(0).sum())} ({df['coord_valida'].eq(0).mean():.1%})",
        f"Celulas de 500 m: {df.loc[df['coord_valida'].eq(1), 'celula_500m'].nunique()}",
        f"Prefixos de logradouro completados: {len(prefixos)}",
    ]
    for origem, destino in prefixos.items():
        linhas.append(f"  prefixo {origem} -> {destino}")
    linhas.append("")
    for ano, parte in df.groupby(df["ano"]):
        linhas.append(f"Ano {ano}: {len(parte)} ocorrencias urbanas")
    linhas.append("Top 10 por ano (taxa mensal):")
    for ano, mes_fim, n_meses in ((2024, 12, 12), (2025, 12, 12), (2026, 9, 9)):
        ranking = agregar(df, ano, 1, ano, mes_fim).sort_values("ocorrencias", ascending=False).head(10)
        nomes = ", ".join(
            f"{nome} ({int(row.ocorrencias)})" for nome, row in ranking.iterrows()
        )
        linhas.append(f"  {ano}: {nomes}")
    linhas += [
        "",
        f"Treino: atributos 2024 ({len(x_treino)} logradouros); alvo 2025.",
        f"Limiar de treino (taxa mensal): {limiar_treino:.3f} ocorrencias/mes",
        f"Positivos no treino: {int(y_treino.sum())} ({y_treino.mean():.1%})",
        f"Teste: atributos 2025 ({len(x_teste)} logradouros); alvo jan-set 2026.",
        f"Limiar de teste (taxa mensal): {limiar_teste:.3f} ocorrencias/mes",
        f"Positivos no teste: {int(y_teste.sum())} ({y_teste.mean():.1%})",
        "",
    ]

    resultados = []
    base_maioria_tr = avaliar_baseline_maioria(y_treino)
    base_maioria_te = avaliar_baseline_maioria(y_teste)
    base_pers_tr = avaliar_persistencia(x_treino, y_treino, limiar_treino)
    base_pers_te = avaliar_persistencia(x_teste, y_teste, limiar_teste)
    resultados.append(("Baseline majoritária", base_maioria_tr, base_maioria_te, "sempre classe 0", None, None))
    resultados.append(
        (
            "Baseline de persistência",
            base_pers_tr,
            base_pers_te,
            f"taxa mensal da janela de atributos >= limiar ({limiar_teste:.3f} no teste)",
            None,
            None,
        )
    )

    buscas = {}
    for nome, (estimador, grade, cv) in grade_modelos().items():
        busca = ajustar(nome, estimador, grade, cv, x_treino, y_treino)
        pred_tr, score_tr = prever(busca, x_treino)
        pred_te, score_te = prever(busca, x_teste)
        resultados.append(
            (
                nome,
                metricas(y_treino, pred_tr, score_tr),
                metricas(y_teste, pred_te, score_te),
                str(busca.best_params_),
                float(busca.best_score_),
                (pred_te, score_te),
            )
        )
        buscas[nome] = busca
        linhas.append(
            f"{nome}: melhor CV F1={busca.best_score_:.3f} params={busca.best_params_}"
        )

    linhas.append("")
    linhas.append(
        "Modelo | F1 treino | F1 teste | Acuracia | Precisao | Recall | AUC | Params"
    )
    campeao_nome = None
    campeao_f1 = -1.0
    campeao_pred = None
    for nome, treino, teste, params, cv_f1, pred in resultados:
        linhas.append(
            f"{nome} | {fmt(treino['f1'])} | {fmt(teste['f1'])} | {fmt(teste['acuracia'])} | "
            f"{fmt(teste['precisao'])} | {fmt(teste['recall'])} | {fmt(teste['auc'])} | {params}"
        )
        if pred is not None and teste["f1"] > campeao_f1:
            campeao_f1 = teste["f1"]
            campeao_nome = nome
            campeao_pred = pred

    # A regra de persistência entra na escolha se for a melhor no F1 do teste.
    if base_pers_te["f1"] >= campeao_f1:
        campeao_nome = "Baseline de persistência"
        campeao_pred = (
            (x_teste["taxa_mensal"] >= limiar_teste).astype(int).to_numpy(),
            x_teste["taxa_mensal"].to_numpy(),
        )

    pred_te, _ = campeao_pred
    matriz = confusion_matrix(y_teste, pred_te, labels=[0, 1])
    linhas += [
        "",
        f"Campeao pelo F1 da classe alta no teste: {campeao_nome}",
        f"Matriz [[VN, FP], [FN, VP]]: {matriz.tolist()}",
    ]

    comparacao = y_teste.to_frame("observado")
    comparacao["previsto"] = pred_te
    comparacao["taxa_2025"] = x_teste["taxa_mensal"]
    comparacao["taxa_2026"] = fut_teste["ocorrencias"].reindex(comparacao.index).fillna(0) / 9
    falsos_neg = comparacao.loc[
        (comparacao["observado"] == 1) & (comparacao["previsto"] == 0)
    ].sort_values("taxa_2026", ascending=False)
    falsos_pos = comparacao.loc[
        (comparacao["observado"] == 0) & (comparacao["previsto"] == 1)
    ].sort_values("taxa_2025", ascending=False)
    linhas.append("Falsos negativos (observado alto em 2026, previsto nao):")
    for nome, row in falsos_neg.head(12).iterrows():
        linhas.append(
            f"  {nome} | 2025 {row['taxa_2025']:.2f}/mes | 2026 {row['taxa_2026']:.2f}/mes"
        )
    linhas.append("Falsos positivos (previsto alto, observado nao em 2026):")
    for nome, row in falsos_pos.head(12).iterrows():
        linhas.append(
            f"  {nome} | 2025 {row['taxa_2025']:.2f}/mes | 2026 {row['taxa_2026']:.2f}/mes"
        )

    for nome, busca in buscas.items():
        serie = importancia(busca)
        if serie is None:
            continue
        linhas.append(f"Importancia/coeficiente absoluto — {nome}:")
        for atributo, valor in serie.items():
            linhas.append(f"  {atributo}: {valor:.4f}")

    grafico_serie_longa(df, SAIDA / "grafico_serie_2024_2026.png")
    grafico_f1(
        [(nome, treino["f1"], teste["f1"]) for nome, treino, teste, *_ in resultados],
        SAIDA / "grafico_f1_modelos.png",
    )
    grafico_matriz(
        matriz,
        SAIDA / "grafico_matriz_campeao.png",
        f"Matriz de confusão — {campeao_nome}",
    )

    texto = "\n".join(linhas) + "\n"
    (SAIDA / "metricas_modelagem.txt").write_text(texto, encoding="utf-8")
    print(texto)


if __name__ == "__main__":
    main()
