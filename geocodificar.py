"""Recupera coordenada dos sinistros urbanos de Guarulhos sem ponto utilizável.

Dois passos, nesta ordem:

1. Se a via já tem outros eventos com coordenada válida, o registro herda a
   mediana dessa via. A origem fica "mesma_via".
2. Via sem nenhum ponto válido vai uma vez à API do OpenStreetMap (Nominatim).
   Só entra resultado dentro do retângulo do município. A origem fica "api".

Coordenada original válida não é substituída. O modelo continua por logradouro;
este script não retreina nada.

A API pública aceita uma consulta por segundo. O cache em saida/geocode_cache.json
permite retomar a rodada.

Executar com:
    py -3 geocodificar.py
"""

from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

import pandas as pd

from modelagem import carregar_recorte
from preparacao_dados import LAT_MAX, LAT_MIN, LON_MAX, LON_MIN, PASSO_CELULA

BASE = Path(__file__).resolve().parent
SAIDA = BASE / "saida"
CACHE = SAIDA / "geocode_cache.json"
RESUMO = SAIDA / "geocodificacao_resumo.txt"
TABELA = SAIDA / "coordenadas_integradas.csv"

URL = "https://nominatim.openstreetmap.org/search"
INTERVALO = 1.1
AGENTE = "QueryHunters-DPMI/1.0 (trabalho academico; Faculdade Impacta; Guarulhos)"


def dentro(lat: float, lon: float) -> bool:
    return LAT_MIN <= lat <= LAT_MAX and LON_MIN <= lon <= LON_MAX


def consultar(nome: str, limitado: bool) -> dict:
    params = {
        "format": "jsonv2",
        "limit": 1,
        "countrycodes": "br",
        "q": f"{nome}, Guarulhos, Sao Paulo, Brasil",
    }
    if limitado:
        params["bounded"] = 1
        params["viewbox"] = f"{LON_MIN},{LAT_MAX},{LON_MAX},{LAT_MIN}"
    url = URL + "?" + urllib.parse.urlencode(params)
    pedido = urllib.request.Request(url, headers={"User-Agent": AGENTE, "Accept-Language": "pt-BR"})
    with urllib.request.urlopen(pedido, timeout=30) as resposta:
        corpo = json.loads(resposta.read().decode("utf-8"))
    if not corpo:
        return {"status": "vazio", "lat": None, "lon": None, "nome_mapa": ""}
    item = corpo[0]
    lat = float(item["lat"])
    lon = float(item["lon"])
    if not dentro(lat, lon):
        return {"status": "fora", "lat": lat, "lon": lon, "nome_mapa": item.get("display_name", "")}
    return {"status": "ok", "lat": lat, "lon": lon, "nome_mapa": item.get("display_name", "")}


def buscar(nome: str) -> dict:
    primeiro = consultar(nome, limitado=True)
    time.sleep(INTERVALO)
    if primeiro["status"] == "ok":
        return primeiro
    segundo = consultar(nome, limitado=False)
    time.sleep(INTERVALO)
    if segundo["status"] == "ok":
        return segundo
    return segundo if segundo["status"] != "vazio" else primeiro


def carregar_cache() -> dict:
    if not CACHE.exists():
        return {}
    return json.loads(CACHE.read_text(encoding="utf-8"))


def gravar_cache(cache: dict) -> None:
    CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=1), encoding="utf-8")


def celulas(lat: pd.Series, lon: pd.Series, validas: pd.Series) -> int:
    if not validas.any():
        return 0
    lat_cel = (lat[validas] / PASSO_CELULA).round().mul(PASSO_CELULA).round(3)
    lon_cel = (lon[validas] / PASSO_CELULA).round().mul(PASSO_CELULA).round(3)
    return int(pd.Series(list(zip(lat_cel, lon_cel, strict=True))).nunique())


def main() -> None:
    SAIDA.mkdir(exist_ok=True)
    df, bruto_n, _prefixos = carregar_recorte()
    sem = df["coord_valida"].eq(0)
    mediana = (
        df.loc[df["coord_valida"].eq(1)]
        .groupby("logradouro_padronizado")[["latitude", "longitude"]]
        .median()
    )

    df["lat_integrada"] = df["latitude"]
    df["lon_integrada"] = df["longitude"]
    df["origem_coordenada"] = "original"
    df.loc[sem, "origem_coordenada"] = "ausente"

    herda = sem & df["logradouro_padronizado"].isin(mediana.index)
    df.loc[herda, "lat_integrada"] = df.loc[herda, "logradouro_padronizado"].map(mediana["latitude"])
    df.loc[herda, "lon_integrada"] = df.loc[herda, "logradouro_padronizado"].map(mediana["longitude"])
    df.loc[herda, "origem_coordenada"] = "mesma_via"

    faltam = sorted(
        nome
        for nome in df.loc[df["origem_coordenada"].eq("ausente"), "logradouro_padronizado"].dropna().unique()
        if str(nome).strip()
    )
    cache = carregar_cache()
    novas = [nome for nome in faltam if nome not in cache]
    log = SAIDA / "geocodificacao_progresso.txt"
    log.write_text(f"consultas novas: {len(novas)} de {len(faltam)}\n", encoding="utf-8")

    for indice, nome in enumerate(novas, start=1):
        try:
            cache[nome] = buscar(nome)
        except Exception as erro:  # noqa: BLE001 — a rodada precisa continuar e ficar registrada
            cache[nome] = {"status": "erro", "lat": None, "lon": None, "nome_mapa": str(erro)}
            time.sleep(INTERVALO)
        if indice % 20 == 0 or indice == len(novas):
            gravar_cache(cache)
            with log.open("a", encoding="utf-8") as arquivo:
                arquivo.write(f"{indice}/{len(novas)} {cache[nome]['status']}\n")

    gravar_cache(cache)

    for nome, item in cache.items():
        if item.get("status") != "ok":
            continue
        mask = df["origem_coordenada"].eq("ausente") & df["logradouro_padronizado"].eq(nome)
        df.loc[mask, "lat_integrada"] = item["lat"]
        df.loc[mask, "lon_integrada"] = item["lon"]
        df.loc[mask, "origem_coordenada"] = "api"

    integrada_ok = df["origem_coordenada"].ne("ausente")
    contagem = df["origem_coordenada"].value_counts()
    ruas_api = sorted(nome for nome, item in cache.items() if item.get("status") == "ok" and nome in set(faltam))
    ruas_falha = sorted(nome for nome in faltam if cache.get(nome, {}).get("status") != "ok")

    saida = df.loc[:, [
        "id_sinistro",
        "logradouro_padronizado",
        "latitude",
        "longitude",
        "coord_valida",
        "lat_integrada",
        "lon_integrada",
        "origem_coordenada",
    ]].copy()
    saida.to_csv(TABELA, index=False, encoding="utf-8")

    linhas = [
        "GEOREFERENCIAMENTO — VIAS URBANAS DE GUARULHOS",
        f"Registros estaduais lidos: {bruto_n}",
        f"Registros urbanos: {len(df)}",
        f"Sem coordenada original utilizavel: {int(sem.sum())}",
        f"Origem original: {int(contagem.get('original', 0))}",
        f"Origem mesma_via: {int(contagem.get('mesma_via', 0))}",
        f"Origem api: {int(contagem.get('api', 0))}",
        f"Ainda ausente: {int(contagem.get('ausente', 0))}",
        f"Vias consultadas na API: {len(faltam)}",
        f"Vias com ponto aceito: {len(ruas_api)}",
        f"Vias sem ponto aceito: {len(ruas_falha)}",
        f"Celulas de 500 m com a coordenada original: {celulas(df['latitude'], df['longitude'], df['coord_valida'].eq(1))}",
        f"Celulas de 500 m com a coordenada integrada: {celulas(df['lat_integrada'], df['lon_integrada'], integrada_ok)}",
        "",
        "Vias sem ponto aceito:",
        *ruas_falha,
    ]
    RESUMO.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    log.write_text("fim\n" + "\n".join(linhas[:12]) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
