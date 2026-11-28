"""
Fase 3 do CRISP-DM — Preparação dos dados.

Projeto: Previsão de zonas de risco de acidentes em vias urbanas de Guarulhos/SP
Equipe: Query Hunters
Fonte: Infosiga-SP, arquivo sinistros_08-2026.csv

Executar com:
    py preparacao_dados.py
"""

from pathlib import Path
import unicodedata

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
ARQUIVO_ENTRADA = BASE_DIR / "sinistros_08-2026.csv"
PASTA_SAIDA = BASE_DIR / "saida"

# Extensão aproximada do município. Pontos fora dela não entram na análise espacial.
LAT_MIN, LAT_MAX = -23.55, -23.30
LON_MIN, LON_MAX = -46.60, -46.30

# Célula de cerca de 500 m (0,005 grau). Serve para agrupar ocorrências próximas.
PASSO_CELULA = 0.005

COLUNAS_QUANTIDADE = [
    "qtd_pedestre",
    "qtd_bicicleta",
    "qtd_motocicleta",
    "qtd_automovel",
    "qtd_onibus",
    "qtd_caminhao",
    "qtd_veic_outros",
    "qtd_veic_nao_disponivel",
    "qtd_gravidade_fatal",
    "qtd_gravidade_grave",
    "qtd_gravidade_leve",
    "qtd_gravidade_ileso",
    "qtd_gravidade_nao_disponivel",
]

COLUNAS_FLAG = [
    "tp_sinistro_atrop_pedestre",
    "tp_sinistro_atrop_vitima_fora_veic",
    "tp_sinistro_colisao_frontal",
    "tp_sinistro_colisao_traseira",
    "tp_sinistro_colisao_lateral",
    "tp_sinistro_colisao_transversal",
    "tp_sinistro_colisao_outros",
    "tp_sinistro_choque",
    "tp_sinistro_atrop_animal",
    "tp_sinistro_capotamento",
    "tp_sinistro_engavetamento",
    "tp_sinistro_tombamento",
    "tp_sinistro_outros",
    "tp_sinistro_nao_disponivel",
]

# Nomes cortados no limite de 50 caracteres da base, grafias diferentes
# e um logradouro gravado sem o hífen.
MAPA_LOGRADOURO = {
    "AVENIDA PRESIDENTE HUMBERTO DE ALENCAR CASTELO BRA": (
        "AVENIDA PRESIDENTE HUMBERTO DE ALENCAR CASTELO BRANCO"
    ),
    "AVENIDA SARGENTO DA AERONAUTICA JAIME REGALO PEREI": (
        "AVENIDA SARGENTO DA AERONAUTICA JAIME REGALO PEREIRA"
    ),
    "ESTRADA PRESIDENTE JUSCELINO KUBITSCHECK DE OLIVEI": (
        "ESTRADA PRESIDENTE JUSCELINO KUBITSCHEK DE OLIVEIRA"
    ),
    "ESTRADA PRESIDENTE JUSCELINO KUBITSCHEK DE OLIVEIR": (
        "ESTRADA PRESIDENTE JUSCELINO KUBITSCHEK DE OLIVEIRA"
    ),
    "ESTRADA JUSCELINO KUBITSCHECK DE OLIVEIRA": (
        "ESTRADA PRESIDENTE JUSCELINO KUBITSCHEK DE OLIVEIRA"
    ),
    "ESTRADA GUARULHOSNAZARE": "ESTRADA GUARULHOS-NAZARE",
}

ORDEM_SEVERIDADE = {
    "NAO INFORMADA": 0,
    "ILESO": 1,
    "LEVE": 2,
    "GRAVE": 3,
    "FATAL": 4,
}


def carregar() -> tuple[pd.DataFrame, int]:
    bruto = pd.read_csv(ARQUIVO_ENTRADA, sep=";", encoding="latin-1", dtype=str)
    bruto.columns = bruto.columns.str.strip()
    return bruto, len(bruto)


def filtrar_escopo(bruto: pd.DataFrame) -> pd.DataFrame:
    municipio = bruto["municipio"].str.strip().str.upper()
    tipo_via = bruto["tipo_via"].str.strip().str.upper()
    return bruto.loc[(municipio == "GUARULHOS") & (tipo_via == "VIAS URBANAS")].copy()


def sem_acento(texto: str) -> str:
    normalizado = unicodedata.normalize("NFKD", texto)
    return "".join(caractere for caractere in normalizado if not unicodedata.combining(caractere))


def padronizar_logradouro(serie: pd.Series) -> tuple[pd.Series, dict[str, str]]:
    nomes = (
        serie.fillna("")
        .map(sem_acento)
        .str.strip()
        .str.replace(r"\s+", " ", regex=True)
        .str.upper()
    )
    nomes = nomes.replace(MAPA_LOGRADOURO)
    contagem = nomes.value_counts()

    unicos = sorted(set(nomes) - {""})
    prefixos: dict[str, str] = {}
    for curto in unicos:
        candidatos = [
            longo
            for longo in unicos
            if longo != curto and longo.startswith(curto + " ")
        ]
        # Nomes muito curtos, como "RUA 11", nao sao a mesma via que
        # "RUA 11 DE AGOSTO". O nome curto so e completado quando o nome
        # longo aparece pelo menos tanto quanto ele. Isso evita que
        # "PRESIDENTE DUTRA", com centenas de registros, seja engolido
        # por uma grafia rara mais longa.
        if len(candidatos) == 1 and len(curto) >= 15:
            longo = candidatos[0]
            if int(contagem.get(longo, 0)) >= int(contagem.get(curto, 0)):
                prefixos[curto] = longo

    nomes = nomes.replace(prefixos)
    nomes = nomes.replace({"": pd.NA})
    return nomes, prefixos


def classe_severidade(linha: pd.Series) -> str:
    if linha["qtd_gravidade_fatal"] > 0:
        return "FATAL"
    if linha["qtd_gravidade_grave"] > 0:
        return "GRAVE"
    if linha["qtd_gravidade_leve"] > 0:
        return "LEVE"
    if linha["qtd_gravidade_ileso"] > 0:
        return "ILESO"
    return "NAO INFORMADA"


def faixa_pico(hora: int) -> str:
    if 6 <= hora <= 8:
        return "PICO_MANHA"
    if 17 <= hora <= 19:
        return "PICO_TARDE"
    return "FORA_PICO"


def preparar(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, str]]:
    df["id_sinistro"] = df["id_sinistro"].str.strip()

    df["data_hora"] = pd.to_datetime(
        df["data_sinistro"].str.strip() + " " + df["hora_sinistro"].str.strip(),
        format="%d/%m/%Y %H:%M",
    )
    df["hora"] = df["data_hora"].dt.hour
    # Conferência com o campo original, já validado como consistente.
    mapa_dia = {
        "Monday": "Segunda-feira",
        "Tuesday": "Terça-feira",
        "Wednesday": "Quarta-feira",
        "Thursday": "Quinta-feira",
        "Friday": "Sexta-feira",
        "Saturday": "Sábado",
        "Sunday": "Domingo",
    }
    df["dia_semana_ok"] = df["data_hora"].dt.day_name().map(mapa_dia) == df["dia_da_semana"]
    df["fim_de_semana"] = df["dia_da_semana"].isin(["Sábado", "Domingo"]).astype(int)
    df["faixa_pico"] = df["hora"].map(faixa_pico)
    df["horario_pico"] = df["faixa_pico"].ne("FORA_PICO").astype(int)

    df["logradouro_original"] = df["logradouro"].str.strip()
    df["logradouro_padronizado"], prefixos = padronizar_logradouro(df["logradouro"])

    numeros = pd.to_numeric(df["numero_logradouro"], errors="coerce")
    df["numero"] = numeros.round().astype("Int64")
    df["tipo_local"] = df["tipo_local"].fillna("").str.strip().replace({"": "NAO DISPONIVEL"})
    df["tp_sinistro_primario"] = df["tp_sinistro_primario"].fillna("").str.strip()

    for coluna in COLUNAS_QUANTIDADE:
        # Na base do Infosiga o zero vem em branco: só a quantidade positiva é preenchida.
        df[coluna] = pd.to_numeric(df[coluna], errors="coerce").fillna(0).astype(int)

    for coluna in COLUNAS_FLAG:
        df[coluna] = df[coluna].fillna("").str.strip().eq("S").astype(int)

    # A base grava coordenada com virgula decimal.
    df["latitude"] = pd.to_numeric(
        df["latitude"].str.strip().str.replace(",", ".", regex=False),
        errors="coerce",
    )
    df["longitude"] = pd.to_numeric(
        df["longitude"].str.strip().str.replace(",", ".", regex=False),
        errors="coerce",
    )
    dentro = df["latitude"].between(LAT_MIN, LAT_MAX) & df["longitude"].between(LON_MIN, LON_MAX)
    df["coord_valida"] = dentro.fillna(False).astype(int)

    lat_cel = (df["latitude"] / PASSO_CELULA).round().mul(PASSO_CELULA).round(3)
    lon_cel = (df["longitude"] / PASSO_CELULA).round().mul(PASSO_CELULA).round(3)
    df["celula_500m"] = pd.Series(pd.NA, index=df.index, dtype="string")
    validas = df["coord_valida"].eq(1)
    df.loc[validas, "celula_500m"] = [
        f"{lat:.3f},{lon:.3f}"
        for lat, lon in zip(lat_cel[validas], lon_cel[validas], strict=True)
    ]

    df["severidade"] = df.apply(classe_severidade, axis=1)
    df["severidade_ordem"] = df["severidade"].map(ORDEM_SEVERIDADE).astype(int)
    df["qtd_vitimas"] = (
        df["qtd_gravidade_fatal"] + df["qtd_gravidade_grave"] + df["qtd_gravidade_leve"]
    )
    df["houve_vitima"] = df["qtd_vitimas"].gt(0).astype(int)
    df["tem_pedestre"] = df["qtd_pedestre"].gt(0).astype(int)
    df["tem_bicicleta"] = df["qtd_bicicleta"].gt(0).astype(int)
    df["tem_motocicleta"] = df["qtd_motocicleta"].gt(0).astype(int)
    df["tem_automovel"] = df["qtd_automovel"].gt(0).astype(int)
    df["sinistro_nao_classificado"] = df["tp_sinistro_primario"].eq("NAO DISPONIVEL").astype(int)

    return df, prefixos


def ranking_logradouros(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("logradouro_padronizado", dropna=False)
        .agg(
            ocorrencias=("id_sinistro", "size"),
            com_coordenada=("coord_valida", "sum"),
            fatais=("qtd_gravidade_fatal", "sum"),
            graves=("qtd_gravidade_grave", "sum"),
            vitimas=("qtd_vitimas", "sum"),
            pedestres=("qtd_pedestre", "sum"),
            motocicletas=("qtd_motocicleta", "sum"),
        )
        .sort_values(["ocorrencias", "vitimas"], ascending=False)
        .reset_index()
    )


def relatorio(bruto_n: int, df: pd.DataFrame, prefixos: dict[str, str], ranking: pd.DataFrame) -> str:
    sem_coord = int(df["coord_valida"].eq(0).sum())
    linhas = [
        "PREPARACAO DOS DADOS — VIAS URBANAS DE GUARULHOS",
        "Fonte: sinistros_08-2026.csv (Infosiga-SP, agosto/2026)",
        "",
        f"Registros no arquivo completo: {bruto_n}",
        f"Registros no escopo (Guarulhos + vias urbanas): {len(df)}",
        f"Logradouros distintos depois da padronizacao: {df['logradouro_padronizado'].nunique()}",
        f"Sem coordenada utilizavel: {sem_coord}",
        f"Com coordenada dentro do municipio: {int(df['coord_valida'].sum())}",
        f"Dia da semana confere com a data: {int(df['dia_semana_ok'].sum())} de {len(df)}",
        "",
        "Severidade (maior nivel informado no registro):",
    ]
    for nome, qtd in df["severidade"].value_counts().items():
        linhas.append(f"  {nome}: {qtd}")

    linhas += ["", "Tipo de registro:"]
    for nome, qtd in df["tipo_registro"].value_counts().items():
        linhas.append(f"  {nome}: {qtd}")

    linhas += ["", "Tipo primario do sinistro:"]
    for nome, qtd in df["tp_sinistro_primario"].value_counts().items():
        linhas.append(f"  {nome}: {qtd}")

    linhas += [
        "",
        "Logradouros ajustados por dicionario:",
    ]
    for origem, destino in MAPA_LOGRADOURO.items():
        qtd = int(df["logradouro_original"].eq(origem).sum())
        if qtd:
            linhas.append(f"  {qtd:3}  {origem}  ->  {destino}")

    linhas += ["", "Logradouros completados porque o nome curto era prefixo de um unico nome longo:"]
    if prefixos:
        for origem, destino in prefixos.items():
            qtd = int(df["logradouro_original"].eq(origem).sum())
            linhas.append(f"  {qtd:3}  {origem}  ->  {destino}")
    else:
        linhas.append("  nenhum")

    linhas += [
        "",
        "Decisoes registradas:",
        "- Latitude e longitude usam virgula decimal na base; foram convertidas para ponto.",
        "- Quantidade em branco foi tratada como zero. O Infosiga preenche apenas contagens positivas.",
        "- Severidade NAO INFORMADA significa que nenhuma classe de gravidade veio preenchida.",
        "  Isso concentra as notificacoes, que em geral nao trazem vitimas classificadas.",
        "- Registros sem latitude/longitude foram mantidos e marcados com coord_valida = 0.",
        "- tipo_local vazio foi unificado com NAO DISPONIVEL.",
        "- A celula de 500 m so existe quando a coordenada e valida.",
        "- Um unico mes nao representa o ano. A modelagem preditiva ainda depende de serie historica maior.",
        "",
        "Logradouros com mais ocorrencias:",
    ]
    for _, row in ranking.head(12).iterrows():
        linhas.append(
            f"  {int(row['ocorrencias']):3}  {row['logradouro_padronizado']}"
            f"  | vitimas {int(row['vitimas'])}"
            f"  | pedestres {int(row['pedestres'])}"
            f"  | motos {int(row['motocicletas'])}"
        )
    return "\n".join(linhas) + "\n"


def main() -> None:
    PASTA_SAIDA.mkdir(exist_ok=True)
    bruto, bruto_n = carregar()
    df, prefixos = preparar(filtrar_escopo(bruto))
    ranking = ranking_logradouros(df)

    colunas = [
        "id_sinistro",
        "tipo_registro",
        "data_hora",
        "data_sinistro",
        "hora_sinistro",
        "hora",
        "dia_da_semana",
        "dia_semana_ok",
        "fim_de_semana",
        "turno",
        "faixa_pico",
        "horario_pico",
        "logradouro_original",
        "logradouro_padronizado",
        "numero",
        "tipo_via",
        "tipo_local",
        "latitude",
        "longitude",
        "coord_valida",
        "celula_500m",
        "municipio",
        "tp_sinistro_primario",
        "sinistro_nao_classificado",
        *COLUNAS_QUANTIDADE,
        *COLUNAS_FLAG,
        "severidade",
        "severidade_ordem",
        "qtd_vitimas",
        "houve_vitima",
        "tem_pedestre",
        "tem_bicicleta",
        "tem_motocicleta",
        "tem_automovel",
    ]
    df = df[colunas].sort_values(["data_hora", "id_sinistro"])

    arquivo_base = PASTA_SAIDA / "sinistros_guarulhos_vias_urbanas.csv"
    arquivo_ranking = PASTA_SAIDA / "ranking_logradouros.csv"
    arquivo_relatorio = PASTA_SAIDA / "relatorio_preparacao.txt"

    df.to_csv(arquivo_base, index=False, encoding="utf-8-sig")
    ranking.to_csv(arquivo_ranking, index=False, encoding="utf-8-sig")
    texto = relatorio(bruto_n, df, prefixos, ranking)
    arquivo_relatorio.write_text(texto, encoding="utf-8")
    print(texto)
    print(f"Base preparada: {arquivo_base}")
    print(f"Ranking: {arquivo_ranking}")


if __name__ == "__main__":
    main()
