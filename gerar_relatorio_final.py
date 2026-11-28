"""Gera o relatório final no modelo da disciplina, etapas 1 a 6 do CRISP-DM."""

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

import gerar_relatorio as g

BASE = Path(r"D:\CRISP-DM")
SAIDA_FIG = BASE / "saida"
FOTOS = BASE / "pesquisa_campo"
ARQUIVO = BASE / "Query Hunters - Entrega Final.docx"


def titulo_sub(doc, texto):
    par = doc.add_heading(texto, level=2)
    par.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = par.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(12)
    pf.space_after = Pt(6)
    pf.first_line_indent = Cm(0)
    pf.keep_with_next = True
    pf.page_break_before = False
    for run in par.runs:
        g.fonte_run(run, 12, True)
    return par


def capa(doc):
    tabela = doc.add_table(rows=3, cols=1)
    tabela.autofit = False
    tbl_pr = tabela._tbl.tblPr
    recuo = OxmlElement("w:tblInd")
    recuo.set(qn("w:w"), "0")
    recuo.set(qn("w:type"), "dxa")
    tbl_pr.append(recuo)
    bordas = OxmlElement("w:tblBorders")
    for borda in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{borda}")
        el.set(qn("w:val"), "nil")
        bordas.append(el)
    tbl_pr.append(bordas)
    g.larguras(tabela, [16])
    blocos = [
        [
            ("FACULDADE IMPACTA DE TECNOLOGIA", 14, True, 0),
            ("Disciplina: Data Project: Modeling & Implementation", 12, False, 14),
            ("Professor responsável: Prof. Gilberto Alves Pereira", 12, False, 2),
        ],
        [
            ("RELATÓRIO DE ENTREGA FINAL", 16, True, 0),
            ("Projeto de machine learning (CRISP-DM — etapas 1 a 6)", 13, True, 10),
            (
                "Mobilidade urbana: previsão de zonas de concentração de sinistros "
                "em vias urbanas de Guarulhos/SP",
                12,
                False,
                14,
            ),
            ("Query Hunters", 14, True, 22),
        ],
        [
            ("Data de entrega final: 28/11/2026", 12, False, 0),
            ("São Paulo", 12, False, 8),
            ("Novembro de 2026", 12, False, 2),
        ],
    ]
    for linha, bloco, centimetros, posicao in zip(
        tabela.rows, blocos, (5.2, 12.0, 5.6), ("top", "center", "bottom"), strict=True
    ):
        g.altura_linha(linha, centimetros)
        g.alinhar_celula(linha.cells[0], posicao)
        g.escrever_bloco(linha.cells[0], bloco)


def referencias(doc):
    g.titulo_fase(doc, "REFERÊNCIAS BIBLIOGRÁFICAS")
    entradas = [
        [
            ("QUERY HUNTERS. ", False, False),
            (
                "Projeto CRISP-DM: previsão de zonas de concentração de sinistros "
                "em vias urbanas de Guarulhos",
                True,
                False,
            ),
            (
                ". São Paulo, 2026. Código e scripts do projeto "
                "(preparacao_dados.py, eda_inicial.py, modelagem.py e "
                "gerar_relatorio_final.py). Disponível em: "
                "https://github.com/luizguilherme-hue/query-hunters. "
                "Acesso em: 28 nov. 2026.",
                False,
                False,
            ),
        ],
        [
            ("QUERY HUNTERS. ", False, False),
            ("Escuta na via, Guarulhos, 28 nov. 2026", True, False),
            (
                ". Dezoito fichas (dez respostas e oito recusas), dez fotografias e quatro "
                "vídeos, coletados no aplicativo Query Hunters — escuta na via. "
                "Disponível em: https://query-hunters-escuta-na-via.ai.studio/. "
                "Acesso em: 28 nov. 2026. Arquivo query-hunters-fichas-20261128-1355.json "
                "e mídias na pasta pesquisa_campo do projeto.",
                False,
                False,
            ),
        ],
        [
            ("CHAPMAN, Pete et al. ", False, False),
            ("CRISP-DM 1.0: step-by-step data mining guide", True, False),
            (". [S. l.]: SPSS, 2000.", False, False),
        ],
        [
            ("PEDREGOSA, Fabian et al. Scikit-learn: machine learning in Python. ", False, False),
            ("Journal of Machine Learning Research", True, False),
            (", v. 12, p. 2825-2830, 2011.", False, False),
        ],
        [
            ("MCKINNEY, Wes. Data structures for statistical computing in Python. In: ", False, False),
            ("Proceedings of the 9th Python in Science Conference", True, False),
            (". Austin: SciPy, 2010. p. 56-61.", False, False),
        ],
        [
            ("SÃO PAULO (Estado). Departamento Estadual de Trânsito. ", False, False),
            ("Eventos de sinistro", True, False),
            (
                ". São Paulo: Dados Abertos SP, 2026. Disponível em: "
                "https://dadosabertos.sp.gov.br/dataset/eventos-de-sinistro. "
                "Acesso em: 7 nov. 2026.",
                False,
                False,
            ),
        ],
        [
            ("SÃO PAULO (Estado). Departamento Estadual de Trânsito. ", False, False),
            ("Infosiga: Sistema de Informações Gerenciais de Sinistros de Trânsito", True, False),
            (
                ". São Paulo, 2026. Disponível em: https://infosiga.detran.sp.gov.br/. "
                "Acesso em: 7 nov. 2026.",
                False,
                False,
            ),
        ],
    ]
    for partes in entradas:
        g.trechos(doc, partes, recuo=False, antes=0, depois=12, entrelinha=1.0)


def dicionario():
    linhas = [
        ["id_sinistro", "Texto", "Código único do evento", "Identificador do Infosiga", "Identificador"],
        ["tipo_registro", "Categórica", "Classe do lançamento", "Notificação, sinistro não fatal ou sinistro fatal", "Preditiva"],
        ["data_sinistro", "Data", "Dia do evento", "dd/mm/aaaa", "Preditiva"],
        ["ano_sinistro", "Inteiro", "Ano do evento", "2024, 2025 ou 2026", "Apoio"],
        ["mes_sinistro", "Inteiro", "Mês do evento", "1 a 12", "Preditiva"],
        ["dia_sinistro", "Inteiro", "Dia do mês", "1 a 31", "Apoio"],
        ["hora_sinistro", "Hora", "Hora e minuto", "hh:mm", "Preditiva"],
        ["ano_mes_sinistro", "Texto", "Ano e mês juntos", "ano/mês", "Apoio"],
        ["dia_da_semana", "Categórica", "Dia da semana informado", "Segunda-feira a domingo", "Preditiva"],
        ["turno", "Categórica", "Turno informado", "Madrugada, manhã, tarde ou noite", "Preditiva"],
        ["logradouro", "Texto", "Nome da via, às vezes cortado em 50 caracteres", "Texto livre", "Preditiva"],
        ["numero_logradouro", "Numérico", "Número na via. Não foi usado como posição", "Inteiro, com extremos inválidos", "Apoio"],
        ["tipo_via", "Categórica", "Classe da via. O recorte fica em vias urbanas", "Vias urbanas, estradas e rodovias ou não disponível", "Apoio"],
        ["tipo_local", "Categórica", "Local público ou privado", "Público, privado, não disponível ou em branco", "Apoio"],
        ["latitude", "Numérico", "Latitude, com vírgula decimal na origem", "Grau decimal; pode faltar", "Preditiva"],
        ["longitude", "Numérico", "Longitude, com vírgula decimal na origem", "Grau decimal; pode faltar", "Preditiva"],
        ["cod_ibge", "Código", "Código IBGE do município", "Código de Guarulhos no recorte", "Apoio"],
        ["municipio", "Texto", "Município do evento", "Guarulhos no recorte", "Apoio"],
        ["regiao_administrativa", "Texto", "Região administrativa do Estado", "Texto da base", "Apoio"],
        ["administracao", "Texto", "Órgão que administra a via", "Texto da base", "Apoio"],
        ["conservacao", "Texto", "Órgão de conservação da via", "Texto da base", "Apoio"],
        ["circunscricao", "Categórica", "Circunscrição da via", "Texto da base", "Apoio"],
        ["tp_sinistro_primario", "Categórica", "Tipo principal do sinistro", "Colisão, atropelamento, choque, outros ou não disponível", "Preditiva"],
        ["qtd_pedestre", "Inteiro", "Pedestres envolvidos. Branco lido como zero", "0 ou mais", "Preditiva"],
        ["qtd_bicicleta", "Inteiro", "Bicicletas envolvidas. Branco lido como zero", "0 ou mais", "Preditiva"],
        ["qtd_motocicleta", "Inteiro", "Motocicletas envolvidas. Branco lido como zero", "0 ou mais", "Preditiva"],
        ["qtd_automovel", "Inteiro", "Automóveis envolvidos. Branco lido como zero", "0 ou mais", "Preditiva"],
        ["qtd_onibus", "Inteiro", "Ônibus envolvidos. Branco lido como zero", "0 ou mais", "Preditiva"],
        ["qtd_caminhao", "Inteiro", "Caminhões envolvidos. Branco lido como zero", "0 ou mais", "Preditiva"],
        ["qtd_veic_outros", "Inteiro", "Outros veículos. Branco lido como zero", "0 ou mais", "Preditiva"],
        ["qtd_veic_nao_disponivel", "Inteiro", "Veículos sem classe. Branco lido como zero", "0 ou mais", "Preditiva"],
        ["qtd_gravidade_fatal", "Inteiro", "Vítimas fatais. Branco lido como zero", "0, 1 ou 2 neste recorte", "Preditiva"],
        ["qtd_gravidade_grave", "Inteiro", "Vítimas graves. Branco lido como zero", "0 ou mais", "Preditiva"],
        ["qtd_gravidade_leve", "Inteiro", "Vítimas leves. Branco lido como zero", "0 ou mais", "Preditiva"],
        ["qtd_gravidade_ileso", "Inteiro", "Pessoas ilesas informadas. Branco lido como zero", "0 ou mais", "Preditiva"],
        ["qtd_gravidade_nao_disponivel", "Inteiro", "Vítimas sem classe de gravidade", "0 ou mais", "Preditiva"],
        ["tp_sinistro_atrop_pedestre", "Indicador", "Subtipo: atropelamento de pedestre", "S ou vazio", "Apoio"],
        ["tp_sinistro_atrop_vitima_fora_veic", "Indicador", "Subtipo: vítima atropelada fora do veículo", "S ou vazio", "Apoio"],
        ["tp_sinistro_colisao_frontal", "Indicador", "Subtipo: colisão frontal", "S ou vazio", "Apoio"],
        ["tp_sinistro_colisao_traseira", "Indicador", "Subtipo: colisão traseira", "S ou vazio", "Apoio"],
        ["tp_sinistro_colisao_lateral", "Indicador", "Subtipo: colisão lateral", "S ou vazio", "Apoio"],
        ["tp_sinistro_colisao_transversal", "Indicador", "Subtipo: colisão transversal", "S ou vazio", "Apoio"],
        ["tp_sinistro_colisao_outros", "Indicador", "Subtipo: outra colisão", "S ou vazio", "Apoio"],
        ["tp_sinistro_choque", "Indicador", "Subtipo: choque", "S ou vazio", "Apoio"],
        ["tp_sinistro_atrop_animal", "Indicador", "Subtipo: atropelamento de animal", "S ou vazio", "Apoio"],
        ["tp_sinistro_capotamento", "Indicador", "Subtipo: capotamento", "S ou vazio", "Apoio"],
        ["tp_sinistro_engavetamento", "Indicador", "Subtipo: engavetamento", "S ou vazio", "Apoio"],
        ["tp_sinistro_tombamento", "Indicador", "Subtipo: tombamento", "S ou vazio", "Apoio"],
        ["tp_sinistro_outros", "Indicador", "Subtipo: outros", "S ou vazio", "Apoio"],
        ["tp_sinistro_nao_disponivel", "Indicador", "Subtipo não disponível", "S ou vazio", "Apoio"],
        ["alta_concentracao", "Categórica", "Alvo construído na etapa 3. Não vem no CSV. Vale 1 se o logradouro teve pelo menos 1 ocorrência por mês na janela seguinte", "0 ou 1", "Variável alvo"],
    ]
    return [[nome.replace("_", "_\u200b"), *resto] for nome, *resto in linhas]


def preencher(doc):
    g.titulo_fase(doc, "ETAPA 1. ENTENDIMENTO DO NEGÓCIO (BUSINESS UNDERSTANDING)")
    g.paragrafo(
        doc,
        "Este relatório segue o modelo de entrega final da disciplina e registra as seis etapas "
        "do CRISP-DM do projeto Query Hunters. O tema é a concentração de sinistros registrados "
        "nas vias urbanas de Guarulhos/SP. As etapas 1 e 2 retomam o relatório parcial. As etapas "
        "3 a 5 usam janeiro de 2024 a dezembro de 2025 para treinar e deixam janeiro a setembro "
        "de 2026 só para o teste. A etapa 6 registra como o resultado é entregue e a escuta "
        "feita em 28/11/2026 em cinco logradouros urbanos de Guarulhos.",
    )
    g.paragrafo(
        doc,
        "A etapa 1 descreve o problema que o modelo tenta ordenar: em quais logradouros os "
        "sinistros registrados tendem a se repetir. Não há empresa contratante. O uso previsto "
        "é apontar, com dado público, por onde começar uma leitura de segurança viária.",
    )

    titulo_sub(doc, "1.1 Informações Gerais do Projeto")
    g.item(doc, "Tema do projeto: mobilidade urbana — previsão de zonas de concentração de sinistros em vias urbanas de Guarulhos/SP.")
    g.item(doc, "Nome da equipe: Query Hunters. Na lista da disciplina o grupo aparece pelo nome, sem número separado.")
    g.item(
        doc,
        "Integrantes: André Felipe dos Santos (RA 2403306); Franklin da Silva Sobrinho "
        "(RA 2404218); Fred da Silva Sobrinho (RA 2302441); Geovanna de Sena Alves (RA 2403956); "
        "Henrique de Jesus Lopes (RA 2404348); Janaína Vicente dos Santos (RA 2302926); "
        "Luiz Guilherme Santos Leite (RA 2404173); Samuel Maciel Nogueira (RA 240415); "
        "Thales Galeno de Sousa (RA 2401034).",
    )
    g.item(
        doc,
        "Stakeholders interessados: quem circula pelas vias urbanas de Guarulhos e quem discute "
        "segurança viária a partir de dado público. Não há gestor contratante nem órgão que tenha "
        "encomendado o modelo.",
    )
    g.item(
        doc,
        "Público impactado: pedestres, ciclistas, motociclistas, motoristas, passageiros de "
        "ônibus, moradores e comerciantes dos trechos em que os registros se concentram.",
    )

    titulo_sub(doc, "1.2 Contexto de Negócio e Parceiro Extensionista")
    g.paragrafo(
        doc,
        "O deslocamento diário em Guarulhos mistura pedestre, ciclista, motociclista, automóvel "
        "e ônibus na mesma via. O sinistro de trânsito é o evento que o projeto consegue observar, "
        "porque o Infosiga-SP, do DETRAN-SP, publica um CSV mensal de eventos. Bombeiros, Polícia "
        "Civil, Polícia Militar e Polícia Rodoviária Federal lançam a ocorrência. O grupo não altera "
        "sinalização, fiscalização nem socorro.",
    )
    g.paragrafo(
        doc,
        "O parceiro extensionista pedido no modelo seria uma organização visitada. Até 28/11/2026 "
        "não há visita, reunião nem foto em CET, concessionária, órgão municipal ou empresa. "
        "O que foi feito nesse dia é a escuta prevista no relatório parcial: abordagem na calçada, "
        "sem nome, com a recusa também registrada, em cinco logradouros urbanos de maior volume. "
        "Saíram 18 fichas, 10 respostas, 10 fotografias e 4 vídeos curtos. A seção 6.2 descreve "
        "o aplicativo usado na coleta, as respostas e o alcance dessa amostra. O modelo continua usando o dado "
        "público do Infosiga e a lista de logradouros que ele ordena.",
    )

    titulo_sub(doc, "1.3 Definição do Problema e Motivação")
    g.paragrafo(
        doc,
        "O problema central é localizar, e em seguida prever, os logradouros urbanos de Guarulhos "
        "em que os sinistros registrados se repetem. De janeiro a setembro de 2026 o Infosiga tem "
        "3.642 sinistros em Guarulhos, dos quais 2.682 são de vias urbanas. Depois da padronização "
        "do nome há 830 logradouros. A mediana é 1 ocorrência. Os dez primeiros somam 599 registros, "
        "22,3% do recorte. A Estrada Presidente Juscelino Kubitschek de Oliveira tem 90 e a Avenida "
        "Papa João Paulo I tem 86.",
    )
    g.paragrafo(
        doc,
        "O impacto visível na base é a vítima: 65 registros com vítima fatal (2,4% do recorte urbano), "
        "além de graves e leves. A base não traz custo de socorro, dano material nem tempo de via "
        "interditada, então o relatório não converte isso em reais. O tratamento atual, pelo que o "
        "arquivo mostra, é o lançamento depois do evento. Abrir o CSV mês a mês não diz qual via "
        "vai continuar concentrando registros na janela seguinte.",
    )

    titulo_sub(doc, "1.4 Objetivo do Projeto e Métricas de Sucesso do Negócio")
    g.paragrafo(
        doc,
        "O objetivo principal é apontar, com o perfil do logradouro numa janela já encerrada, "
        "quais vias terão pelo menos uma ocorrência por mês na janela seguinte. Em 2025, ano "
        "inteiro, isso significa 12 ou mais registros. Em janeiro a setembro de 2026, significa "
        "9 ou mais. Um único registro na janela não entra como alta concentração.",
    )
    g.paragrafo(doc, "Objetivos secundários:")
    for texto in [
        "Ordenar os logradouros pela concentração já observada.",
        "Descrever dia da semana, hora e turno.",
        "Medir a participação de pedestre, bicicleta, motocicleta e automóvel.",
        "Comparar o modelo com duas regras simples: marcar ninguém e repetir quem já estava acima do corte.",
    ]:
        g.item(doc, texto)
    g.paragrafo(
        doc,
        "A meta absoluta no conjunto de teste é F1 de pelo menos 60% na classe de alta concentração. "
        "Ela vale para a árvore, a regressão logística, a random forest e a regra de persistência. "
        "Abaixo de 60% o modelo não é aceito para montar a lista, mesmo com acurácia alta. Entre os "
        "que passam, fica o de maior F1. Precisão, recall e AUC continuam na leitura. Acurácia não "
        "entra na meta: a classe positiva é 3,3% das vias no teste, e a regra que não marca ninguém "
        "chega a cerca de 97% de acurácia com F1 de 0%. O relatório parcial só pedia superar essa "
        "regra. O piso de 60% foi fixado nesta revisão, como corte redondo de utilidade da lista, "
        "e os modelos não foram retreinados para alcançá-lo. A conta precisa continuar refeita a "
        "partir dos CSV públicos, com o alvo e as janelas descritos na etapa 3.",
    )

    titulo_sub(doc, "1.5 Perguntas Analíticas, Hipóteses e Riscos")
    g.paragrafo(doc, "Perguntas da análise:")
    perguntas = [
        "Quais logradouros de Guarulhos concentram mais sinistros nas vias urbanas?",
        "Há padrão de dia da semana, hora ou turno?",
        "Quais usuários aparecem com mais frequência nos registros?",
        "O que acompanha as ocorrências de maior gravidade?",
        "Dá para prever, melhor do que uma regra simples, o logradouro que vai se repetir?",
        "Quem usa a via reconhece como inseguro o trecho apontado pelos dados?",
    ]
    for i, texto in enumerate(perguntas, start=1):
        g.pergunta(doc, i, texto)
    g.paragrafo(doc, "Hipóteses e o que a evidência deste relatório permite dizer:")
    for texto in [
        "H1. Os sinistros não se espalham por igual. Confirmada na etapa 2: mediana de 1 ocorrência e 22,3% do volume nos dez primeiros logradouros.",
        "H2. Dia e hora estão associados a volumes diferentes. Confirmada: sábado e 19 horas são os picos; o mês varia pouco.",
        "H3. Motocicleta e automóvel têm participação relevante. Confirmada: 36,4% e 35,0% dos registros urbanos.",
        "H4. Pedestre e motociclista não aparecem na mesma proporção em todas as vias. A participação global é diferente; o mapa por célula não foi o eixo do modelo final.",
        "H5. A gravidade não segue o mesmo padrão do volume. Confirmada na correlação: hora e fim de semana ficam perto de zero com o número de vítimas; a quantidade de motocicletas acompanha mais (0,64).",
        "H6. Quem usa a via percebe como inseguros os logradouros de maior volume. Parcialmente confirmada na escuta de 28/11/2026: cinco vias, dez respostas de quem aceitou falar. Ninguém marcou o trecho como seguro (cinco “não” e cinco “mais ou menos”). Nove já tinham visto um sinistro ali. A amostra é de um sábado de manhã e vale para esses trechos, não para a cidade.",
        "H7. Dá para separar a alta concentração melhor do que a regra majoritária. Confirmada na etapa 5. Na janela de 2026, a regra que repete quem já passava de uma ocorrência por mês supera os três algoritmos no F1.",
    ]:
        g.item(doc, texto)
    g.paragrafo(doc, "Riscos e limitações que acompanham o projeto:")
    for texto in [
        "Não há volume de veículos nem de pedestres. A conta é de registros, não de taxa por quem passa.",
        "No arquivo do Infosiga, 2.973 dos 10.631 registros urbanos estão sem coordenada utilizável (28,0%). O pipeline recuperou 2.816. Ficaram 157 (1,5%). No recorte de janeiro a setembro de 2026 o arquivo tinha 838 de 2.682 sem ponto (31,2%).",
        "O nome da via é cortado em 50 caracteres e muda de grafia. Uma via pode sumir da série sem que o risco tenha mudado.",
        "O retrato descritivo das figuras usa janeiro a setembro de 2026. O modelo usa janeiro de 2024 a setembro de 2026. O portal publica desde 2015, mas 2015 a 2018 registram sobretudo sinistro fatal e não entram na mesma série.",
        "O arquivo pode ser corrigido depois do download. O modelo aprende o lançamento, não todo sinistro ocorrido.",
        "O grupo não executa obra nem campanha. Outra pessoa precisa usar a lista.",
        "Variáveis que aparecem juntas não estabelecem causa.",
    ]:
        g.item(doc, texto)

    g.titulo_fase(doc, "ETAPA 2. ENTENDIMENTO DOS DADOS (DATA UNDERSTANDING)")
    g.paragrafo(
        doc,
        "A etapa 2 usa uma fonte só: os eventos de sinistro do Infosiga. As bases de pessoas e de "
        "veículos do mesmo sistema não foram ligadas pelo id_sinistro.",
    )

    titulo_sub(doc, "2.1 Fontes de Dados e Descrição dos Conjuntos de Dados")
    g.legenda(doc, "Tabela 1 – Fonte de dados")
    g.adicionar_tabela(
        doc,
        ["Item", "Registro"],
        [
            ["Nome da base", "Eventos de Sinistro"],
            ["Sistema de origem", "Infosiga-SP, DETRAN-SP"],
            ["Responsável pelo dado", "DETRAN-SP, com lançamento de Bombeiros, Polícia Civil, Polícia Militar e PRF"],
            ["Forma de acesso", "CSV público, separador ponto e vírgula, codificação Latin-1"],
            ["Frequência de atualização", "Arquivo mensal, em geral por volta do dia 15 do mês seguinte"],
            ["Histórico disponível", "Série pública desde 2015. O modelo usa janeiro de 2024 a setembro de 2026. 2015 a 2018 ficam de fora porque o cadastro é sobretudo de sinistro fatal"],
            ["Volume aproximado", "515.202 registros nos 33 arquivos; 10.631 no recorte urbano de Guarulhos"],
            ["Sensibilidade", "Dado público, sem identificação de pessoa nesta tabela de eventos"],
        ],
        [5.2, 10.8],
        tamanho=9,
    )
    g.fonte_tabela(doc, "Fonte: elaborada pelo grupo, a partir de Infosiga-SP (SÃO PAULO, 2026).")
    g.legenda(doc, "Tabela 2 – Ficha do conjunto usado no projeto")
    g.adicionar_tabela(
        doc,
        ["Item", "Registro"],
        [
            ["Nome do dataset", "Eventos de sinistro, Guarulhos, vias urbanas, janeiro de 2024 a setembro de 2026"],
            ["Descrição geral", "Um registro por sinistro, com tempo, local, tipo, envolvidos e gravidade"],
            ["Estrutura", "33 CSV de mesmo leiaute, 50 colunas"],
            ["Número de registros", "515.202 no estado; 10.631 vias urbanas em Guarulhos"],
            ["Número de variáveis", "50 na origem; o alvo é construído na etapa 3"],
            ["Período coberto", "1º de janeiro de 2024 a 30 de setembro de 2026"],
            ["Granularidade", "Evento de sinistro, depois agregado por logradouro"],
            ["Chave de identificação", "id_sinistro, sem repetição nos 10.631 registros urbanos"],
        ],
        [5.2, 10.8],
        tamanho=9,
    )
    g.fonte_tabela(doc, "Fonte: elaborada pelo grupo, a partir de Infosiga-SP (SÃO PAULO, 2026).")
    g.legenda(doc, "Tabela 3 – Sinistros em Guarulhos por tipo de via")
    g.adicionar_tabela(
        doc,
        ["Tipo de via", "Registros", "Participação"],
        [
            ["Vias urbanas", "2.682", "73,6%"],
            ["Estradas e rodovias", "950", "26,1%"],
            ["Não disponível", "10", "0,3%"],
            ["Total", "3.642", "100%"],
        ],
        [8.0, 4.0, 4.0],
    )
    g.fonte_tabela(doc, "Fonte: elaborada pelo grupo, a partir de Infosiga-SP (SÃO PAULO, 2026).")
    g.paragrafo(
        doc,
        "O trabalho fica nas 2.682 vias urbanas. Rodovia e estrada saem do recorte porque o tema "
        "do grupo é a via urbana. A média mensal urbana é 298 ocorrências. Junho teve 318 e setembro teve 261.",
    )
    g.legenda(doc, "Tabela 4 – Ocorrências em vias urbanas de Guarulhos, por mês (2026)")
    g.adicionar_tabela(
        doc,
        ["Mês", "Ocorrências"],
        [
            ["Janeiro", "283"],
            ["Fevereiro", "308"],
            ["Março", "298"],
            ["Abril", "280"],
            ["Maio", "316"],
            ["Junho", "318"],
            ["Julho", "305"],
            ["Agosto", "313"],
            ["Setembro", "261"],
            ["Total", "2.682"],
        ],
        [10.0, 6.0],
    )
    g.fonte_tabela(doc, "Fonte: elaborada pelo grupo, a partir de Infosiga-SP (SÃO PAULO, 2026).")
    g.paragrafo(
        doc,
        "A Tabela 4 vai até setembro. Outubro a dezembro de 2026 ainda não entraram. Na série do modelo, "
        "Pela data do evento, 2024 tem 3.984 ocorrências urbanas, 2025 tem 3.965 e janeiro a setembro "
        "de 2026 tem 2.682. Três registros têm a data preenchida e a hora em branco, dois em 2024 "
        "e um em 2025. Eles permanecem nos 10.631 e ficam de fora de qualquer conta que precise da hora. "
        "A média mensal fica em 332, 330 e 298. Não há id_sinistro repetido nos 10.631 registros. "
        "As figuras 1 a 5 detalham 2026. A série completa entra na Figura 6.",
    )

    titulo_sub(doc, "2.2 Dicionário de Dados Inicial")
    g.paragrafo(
        doc,
        "A Tabela 5 lista as 50 colunas do arquivo de eventos e, na última linha, o alvo construído "
        "depois. Quantidade em branco foi lida como zero. Nos subtipos, S significa que o subtipo "
        "ocorreu. O papel Preditiva indica a coluna que entra no perfil do logradouro. Apoio indica "
        "filtro, identificador auxiliar ou campo que não entrou no modelo. A gravidade descreve o "
        "evento; ela não é o alvo. O alvo é a repetição do logradouro na janela seguinte.",
    )
    g.legenda(doc, "Tabela 5 – Dicionário dos eventos de sinistro e do alvo construído")
    g.adicionar_tabela(
        doc,
        ["Variável", "Tipo", "Descrição", "Valores possíveis", "Papel"],
        dicionario(),
        [3.3, 1.9, 4.6, 3.8, 2.4],
        tamanho=7,
    )
    g.fonte_tabela(doc, "Fonte: elaborada pelo grupo, a partir da estrutura do arquivo Eventos de Sinistro (SÃO PAULO, 2026).")

    titulo_sub(doc, "2.3 Análise de Qualidade, Vieses e Outliers")
    g.paragrafo(
        doc,
        "A checagem usa as 2.682 ocorrências urbanas de janeiro a setembro de 2026. Nenhum ajuste desta leitura apagou evento "
        "da parte descritiva. O dia da semana confere com a data nesses registros.",
    )
    g.legenda(doc, "Tabela 6 – Problemas de qualidade e tratamento aplicado")
    g.adicionar_tabela(
        doc,
        ["Verificação", "O que foi encontrado", "Tratamento"],
        [
            ["Valores ausentes", "834 sem latitude e longitude numéricas. Tipo principal não disponível em parte relevante dos registros. Tipo de local vazio em parte dos casos.", "O registro permanece. Coordenada ausente recebe coord_valida = 0. Tipo de local vazio vira não disponível."],
            ["Duplicados", "Nenhum id_sinistro repetido nos 10.631 registros urbanos.", "A chave segue sendo id_sinistro. Não houve exclusão por duplicidade."],
            ["Formatação", "Coordenada com vírgula decimal. Nome de via cortado em 50 caracteres e com grafias diferentes, inclusive Kubitscheck e Kubitschek.", "Vírgula trocada por ponto. Nome padronizado antes da contagem."],
            ["Codificação", "CSV original em Latin-1.", "Leitura em Latin-1."],
            ["Registros inválidos", "4 coordenadas numéricas fora do retângulo aproximado do município. 197 números de logradouro acima do limite do intervalo interquartil; o máximo é 47.687.", "Coordenada fora da área não forma célula. O número da via não posiciona o evento."],
            ["Baixa variabilidade", "Ano, município e tipo de via não variam dentro do recorte de 2026. Bicicleta aparece em 43 registros e vítima fatal em 65.", "Ano, município e tipo de via não entram como preditor. Bicicleta e gravidade permanecem na descrição."],
        ],
        [3.2, 6.4, 6.4],
        tamanho=8,
    )
    g.fonte_tabela(doc, "Fonte: elaborada pelo grupo, a partir de Infosiga-SP (SÃO PAULO, 2026).")
    g.paragrafo(
        doc,
        "O viés de seleção é o do registro oficial: sem boletim ou notificação, o caso não aparece. "
        "No recorte, 1.334 são sinistro não fatal (49,7%), 1.283 são notificação (47,8%) e "
        "65 são sinistro fatal (2,4%). Das notificações, a maior parte não traz vítima classificada. Campo "
        "vazio não foi lido como ausência de lesão. O viés temporal desta descrição é o ano de 2026. "
        "O modelo, na etapa 3, amplia a série para 2024 e 2025. Os anos de 2015 a 2018 continuam "
        "de fora, porque o cadastro é sobretudo de sinistro fatal. O viés de representação é a saída das 950 ocorrências "
        "de estrada e rodovia e a falta de fluxo. Avenida movimentada acumula mais registro. Por isso "
        "o alvo se chama concentração de registros, não risco de cada pessoa que passa.",
    )
    g.paragrafo(
        doc,
        "No volume por logradouro, a mediana é 1 e o limite superior do intervalo interquartil fica "
        "em 3,5. Por esse critério, 133 dos 830 logradouros passam do limite. O máximo é 90. Esses "
        "logradouros são o que o trabalho procura, então não foram cortados. O mesmo intervalo não "
        "foi aplicado a pedestre nem a vítima fatal: como o terceiro quartil é zero, qualquer valor "
        "positivo seria tratado como erro e sumiria com os 188 registros com pedestre e os 65 com "
        "vítima fatal.",
    )
    g.figura(doc, SAIDA_FIG / "grafico_boxplot_logradouro.png", largura=14.5)
    g.legenda(doc, "Figura 1 – Volume de ocorrências por logradouro no recorte urbano de Guarulhos", antes=2)
    g.fonte_tabela(doc, "Fonte: elaborada pelo grupo, a partir de Infosiga-SP (SÃO PAULO, 2026).")

    titulo_sub(doc, "2.4 Análise Exploratória de Dados (EDA) e Principais Descobertas")
    g.paragrafo(
        doc,
        "A exploração usa as 2.682 ocorrências urbanas de janeiro a setembro. A série mensal muda pouco. A semana e a hora mudam mais.",
    )
    g.figura(doc, SAIDA_FIG / "grafico_serie_mensal.png")
    g.legenda(doc, "Figura 2 – Série mensal de ocorrências nas vias urbanas de Guarulhos (2026)", antes=2)
    g.fonte_tabela(doc, "Fonte: elaborada pelo grupo, a partir de Infosiga-SP (SÃO PAULO, 2026).")
    g.paragrafo(
        doc,
        "A hora 19 concentra 202 ocorrências (7,5%). Das 6 às 8 horas há 375 registros (14,0%) e das "
        "17 às 19 horas há 477 (17,8%). Por turno, a noite tem 914 (34,1%), a tarde 822 (30,6%), a "
        "manhã 633 (23,6%) e a madrugada 313 (11,7%).",
    )
    g.figura(doc, SAIDA_FIG / "grafico_dia_semana.png")
    g.legenda(doc, "Figura 3 – Distribuição das ocorrências por dia da semana", antes=2)
    g.fonte_tabela(doc, "Fonte: elaborada pelo grupo, a partir de Infosiga-SP (SÃO PAULO, 2026).")
    g.paragrafo(
        doc,
        "O sábado tem 451 ocorrências (16,8%) e a segunda-feira 325 (12,1%). Quinta-feira, sexta-feira "
        "e o fim de semana reúnem 1.665 ocorrências, 62,1% do recorte.",
    )
    g.figura(doc, SAIDA_FIG / "grafico_top10_logradouros.png", largura=15.5)
    g.legenda(doc, "Figura 4 – Dez logradouros urbanos com mais ocorrências", antes=2)
    g.fonte_tabela(
        doc,
        "Fonte: elaborada pelo grupo, a partir de Infosiga-SP (SÃO PAULO, 2026). "
        "Os rótulos preservam a grafia da base depois da padronização dos nomes truncados.",
    )
    g.paragrafo(
        doc,
        "Depois da padronização, os dez primeiros somam 599 ocorrências (22,3%). A Kubitschek tem 90, "
        "a Papa João Paulo I tem 86, a Presidente Dutra tem 63, a Monteiro Lobato tem 61, a Timóteo "
        "Penteado tem 60 e a Jamil João Zarif tem 52.",
    )
    g.paragrafo(
        doc,
        "Motocicleta aparece em 976 registros (36,4%) e automóvel em 940 (35,0%). Pedestre aparece em "
        "188 (7,0%) e bicicleta em 43 (1,6%). Dos 65 registros com vítima fatal, 44 também têm "
        "motocicleta e 18 têm pedestre.",
    )
    g.figura(doc, SAIDA_FIG / "grafico_correlacao.png", largura=14.2)
    g.legenda(doc, "Figura 5 – Correlação entre hora, fim de semana, envolvidos e vítimas", antes=2)
    g.fonte_tabela(doc, "Fonte: elaborada pelo grupo, a partir de Infosiga-SP (SÃO PAULO, 2026).")
    g.paragrafo(
        doc,
        "A correlação mais alta com o número de vítimas é a quantidade de motocicletas (0,64), depois "
        "automóveis (0,44) e pedestres (0,23). Hora e fim de semana ficam entre −0,05 e 0,02. O "
        "calendário muda a quantidade de ocorrências. Não muda, sozinho, a gravidade média. Evento "
        "com mais veículos também tende a ter mais gente lançada na gravidade. Isso não se lê como causa.",
    )
    g.figura(doc, SAIDA_FIG / "grafico_serie_2024_2026.png", largura=15.5)
    g.legenda(doc, "Figura 6 – Série mensal nas vias urbanas de Guarulhos, de janeiro de 2024 a setembro de 2026", antes=2)
    g.fonte_tabela(doc, "Fonte: elaborada pelo grupo, a partir de Infosiga-SP (SÃO PAULO, 2026).")
    g.paragrafo(
        doc,
        "O patamar mensal de 2024 e de 2025 fica perto de 330 ocorrências e o de 2026 fica perto de 298. "
        "Sete logradouros aparecem entre os dez primeiros nos três anos: a Estrada Presidente Juscelino "
        "Kubitschek de Oliveira, a Avenida Papa João Paulo I, a Avenida Doutor Timóteo Penteado, a Rua "
        "Jamil João Zarif, a Avenida Tiradentes, a Avenida Otávio Braga de Mesquita e a Avenida Brigadeiro "
        "Faria Lima. O nome Presidente Dutra quase não aparece em 2024, concentra 248 registros em 2025 "
        "e 63 de janeiro a setembro de 2026. Essa quebra de grafia impede ler o salto de 2025 como aumento "
        "súbito da via.",
    )

    g.titulo_fase(doc, "ETAPA 3. PREPARAÇÃO DOS DADOS (DATA PREPARATION)")
    g.paragrafo(
        doc,
        "A unidade que entra no algoritmo é o logradouro padronizado, não o evento. O evento responde "
        "onde o registro caiu. A pergunta do modelo é se aquele logradouro volta a se repetir.",
    )

    titulo_sub(doc, "3.1 Limpeza e Tratamento de Inconsistências")
    g.paragrafo(
        doc,
        "Os 33 CSV foram lidos em Latin-1, empilhados e filtrados para Guarulhos e vias urbanas. "
        "Quantidade em branco virou zero, porque o Infosiga preenche a contagem quando ela é positiva. "
        "Coordenada com vírgula virou ponto. Coordenada utilizável é a numérica dentro do retângulo "
        "aproximado do município (−23,55 a −23,30 de latitude e −46,60 a −46,30 de longitude). "
        "Fora isso, coord_valida fica 0. O evento continua na descrição e sai apenas da célula espacial. "
        "O script geocodificar.py recupera esse ponto em dois passos. Se a via já tem outros eventos "
        "com coordenada válida, o registro herda a mediana dessa via. Se a via não tem nenhum ponto, "
        "o nome vai uma vez à API do OpenStreetMap (Nominatim), com uma consulta por segundo, e o "
        "resultado só entra se cair dentro do retângulo do município. A coordenada original válida "
        "não é substituída. O cache fica em saida/geocode_cache.json.",
    )
    g.paragrafo(
        doc,
        "O nome da via foi limpo de espaço repetido, posto em maiúsculas e teve o acento removido, "
        "para que Papa João e Papa Joao, Timóteo e Timoteo, ou Nazaré e Nazare contem como a mesma via. "
        "Um dicionário corrigiu cortes de 50 caracteres e a grafia Kubitscheck/Kubitschek em toda a "
        "série: 311 registros de “ESTRADA PRESIDENTE JUSCELINO KUBITSCHECK DE OLIVEI”, 23 de "
        "“KUBITSCHEK DE OLIVEIR”, 25 de “ESTRADA JUSCELINO KUBITSCHECK DE OLIVEIRA”, 159 de "
        "“ESTRADA GUARULHOSNAZARE”, 70 da Avenida Castelo Branco truncada e 5 da Avenida Jaime Regalo "
        "Pereira truncada. Um nome curto só é completado quando existe um único nome mais longo e esse "
        "nome longo aparece pelo menos tanto quanto o curto. Assim, “AVENIDA PAPA JOAO PAULO” vira "
        "“AVENIDA PAPA JOAO PAULO I” e “AVENIDA MONTEIRO” vira “AVENIDA MONTEIRO LOBATO”. "
        "“PRESIDENTE DUTRA”, com centenas de registros, não é engolido por uma grafia rara mais longa. "
        "Não houve remoção de duplicata: o id_sinistro não se repete nos 10.631 registros. "
        "Dos 2.973 sem coordenada utilizável, 2.555 herdaram a mediana da própria via e 261 "
        "receberam o ponto da API, em 224 vias. Continuam sem ponto 157 registros, em 137 vias "
        "cujo nome é código de mapa, trecho de aeroporto, viaduto ou grafia que a API não situou "
        "dentro de Guarulhos. A recuperação cobre 2.816 dos 2.973, 94,7%. No recorte de janeiro a "
        "agosto de 2026, base do 31,9% citado no relatório parcial, a regra atual encontra 777 "
        "sem coordenada em 2.421 (32,1%). Desses, 738 foram recuperados e 39 continuam sem ponto. "
        "O ponto recuperado localiza a via. O modelo segue por logradouro.",
    )

    titulo_sub(doc, "3.2 Engenharia de Atributos (Feature Engineering) e Transformações")
    g.paragrafo(
        doc,
        "Cada logradouro virou uma linha de taxas, para que uma janela de quatro meses e outra de "
        "seis meses fiquem na mesma escala. Os atributos são: taxa mensal de ocorrências; cobertura "
        "de meses (parcela dos meses da janela com ao menos um registro); proporção de fim de semana, "
        "noite e horário de pico (6–8 h ou 17–19 h); proporção de registros com motocicleta, automóvel, "
        "pedestre, bicicleta e ônibus; proporção com vítima, vítima fatal e vítima grave; proporção de "
        "notificação, de colisão e de atropelamento no tipo principal; proporção com coordenada válida.",
    )
    g.paragrafo(
        doc,
        "Não houve One-Hot Encoding do nome da via. O nome é a unidade da linha. Codificar 1.948 "
        "logradouros faria o modelo decorar a via. Dia da semana e turno entraram como proporção, "
        "não como coluna dummy. A escala padronizada (StandardScaler) foi aplicada só no pipeline "
        "da regressão logística, dentro da validação cruzada. Árvore e random forest usaram as taxas "
        "na escala original.",
    )
    g.paragrafo(
        doc,
        "A célula de cerca de 500 m (0,005 grau) foi calculada quando a coordenada original é válida: "
        "são 605 células. Com a coordenada integrada, a mesma grade passa a 618 células. Ela não é "
        "a unidade do modelo final. A via continua sendo a unidade que uma pessoa reconhece na rua "
        "e que aproveita também os 157 eventos que seguiram sem ponto.",
    )
    g.paragrafo(
        doc,
        "O alvo alta_concentracao vale 1 quando a taxa mensal da janela seguinte é de pelo menos "
        "1 ocorrência por mês. Em 2025, ano inteiro, isso significa 12 ou mais registros. Em janeiro "
        "a setembro de 2026, significa 9 ou mais. O corte fica em taxa, não em contagem bruta, porque "
        "as janelas não têm o mesmo número de meses. Ele foi fixado antes de olhar 2026.",
    )

    titulo_sub(doc, "3.3 Seleção de Variáveis (Feature Selection)")
    g.paragrafo(
        doc,
        "A seleção foi feita antes de olhar 2026. Saíram o identificador, "
        "o número do logradouro, ano, município, tipo de via, código IBGE, região administrativa, "
        "administração, conservação e circunscrição. Ano, município e tipo de via não variam no "
        "recorte. O número do logradouro não é posição confiável. Os 14 indicadores de subtipo não "
        "entraram um a um: colisão e atropelamento já estão no tipo principal. Entraram as 17 taxas "
        "descritas na seção 3.2. Na random forest treinada em 2024–2025, a taxa mensal responde por "
        "0,31 da importância e a cobertura de meses por 0,25. O restante fica abaixo de 0,07. Essa "
        "leitura não escolheu o modelo: a escolha usa o F1 de 2026.",
    )

    titulo_sub(doc, "3.4 Divisão de Treino/Teste e Tratamento de Desbalanceamento")
    g.paragrafo(
        doc,
        "A divisão é temporal. O teste não entra no ajuste nem na escolha de hiperparâmetro.",
    )
    g.legenda(doc, "Tabela 7 – Janelas de treino e de teste")
    g.adicionar_tabela(
        doc,
        ["Papel", "Atributos", "Alvo", "Logradouros", "Classe positiva"],
        [
            ["Treino", "Ano de 2024", "2025 com taxa ≥ 1 por mês", "1.654", "45 (2,7%)"],
            ["Teste", "Ano de 2025", "Janeiro a setembro de 2026 com taxa ≥ 1 por mês", "1.486", "49 (3,3%)"],
        ],
        [2.4, 4.2, 4.6, 2.4, 2.4],
        tamanho=9,
    )
    g.fonte_tabela(doc, "Fonte: elaborada pelo grupo, a partir de Infosiga-SP (SÃO PAULO, 2026).")
    g.paragrafo(
        doc,
        "O modelo aprende a relação entre o perfil de 2024 e o que aconteceu em 2025. "
        "Depois é aplicado, sem novo treino, ao perfil de 2025, e a resposta é conferida "
        "em janeiro a setembro de 2026. Logradouro que só aparece na janela do alvo entra com atributos zerados.",
    )
    g.paragrafo(
        doc,
        "A classe positiva é minoria, agora mais rara do que no recorte de um bimestre: 2,7% no "
        "treino e 3,3% no teste. O tratamento foi class_weight = balanced na árvore, na "
        "regressão logística e na random forest. Não foi usado SMOTE. Um logradouro sintético "
        "não é uma via que se possa visitar, e a amostra de treino tem 45 positivos. A regra de "
        "comparação que marca todo mundo como não prioritário fica com F1 igual a zero nessa "
        "classe, mesmo com acurácia de 0,97.",
    )

    g.titulo_fase(doc, "ETAPA 4. MODELAGEM (MODELING)")
    g.paragrafo(
        doc,
        "O problema é de classificação binária. A saída é se o logradouro entra ou não na lista "
        "de alta concentração na janela seguinte, com pelo menos uma ocorrência por mês.",
    )

    titulo_sub(doc, "4.1 Seleção dos Algoritmos de Machine Learning")
    g.paragrafo(
        doc,
        "Foram comparadas duas regras e três algoritmos. A regra majoritária marca todos como não "
        "prioritários e mostra por que a acurácia engana. A regra de persistência marca quem já "
        "tinha taxa mensal de pelo menos 1 na janela de atributos. A árvore de decisão é o modelo "
        "simples e legível. A regressão logística combina as taxas com coeficientes. A random forest "
        "junta várias árvores rasas. Os três cabem numa tabela de dezenas ou centenas de logradouros "
        "e não pedem a suposição de que o nome da via esteja codificado.",
    )

    titulo_sub(doc, "4.2 Estratégia de Treinamento e Ajuste de Hiperparâmetros")
    g.paragrafo(
        doc,
        "O ajuste usou GridSearchCV com validação cruzada estratificada de 5 folds, só na matriz "
        "de treino (atributos de 2024, alvo de 2025). O critério da busca foi o "
        "F1 da classe positiva. A semente foi 42. A floresta usou 300 árvores.",
    )
    g.legenda(doc, "Tabela 8 – Hiperparâmetros escolhidos na validação cruzada")
    g.adicionar_tabela(
        doc,
        ["Modelo", "Grade pesquisada", "Melhor configuração", "F1 médio na validação"],
        [
            ["Árvore de decisão", "max_depth 2, 3, 4 ou 6; min_samples_leaf 5, 10 ou 20", "max_depth 6; min_samples_leaf 5", "0,52"],
            ["Regressão logística", "C 0,1, 1 ou 10, com StandardScaler", "C 10", "0,54"],
            ["Random forest", "max_depth 3, 5, 8 ou sem limite; min_samples_leaf 3, 5 ou 10", "max_depth 8; min_samples_leaf 3", "0,64"],
        ],
        [3.4, 5.4, 4.6, 2.6],
        tamanho=8,
    )
    g.fonte_tabela(doc, "Fonte: elaborada pelo grupo. Busca feita apenas na janela de treino.")
    g.paragrafo(
        doc,
        "A configuração vencedora de cada algoritmo foi reaplicada à matriz de treino já ajustada "
        "pela busca e, em seguida, à matriz de teste. O ano de 2026 não participou da escolha "
        "de profundidade, de C nem de min_samples_leaf.",
    )

    titulo_sub(doc, "4.3 Diagnóstico de Overfitting e Underfitting")
    g.paragrafo(
        doc,
        "O F1 da classe positiva na janela de treino ficou em 0,69 na árvore, 0,58 na regressão "
        "logística e 0,73 na random forest. Em 2026, os mesmos modelos ficaram em 0,66, 0,35 e "
        "0,714. A árvore e a floresta caem pouco: não há memorização do nome da via, e a profundidade "
        "fica em 6 e 8. A regressão logística cai de 0,58 para 0,35. No teste ela marca quase toda "
        "via quente (recall 0,98) e erra a precisão (0,21). O teto útil, porém, não é o da floresta. "
        "A regra que repete quem já tinha pelo menos uma ocorrência por mês em 2025 chega a F1 0,81 "
        "em 2026, acima dos três algoritmos.",
    )
    g.figura(doc, SAIDA_FIG / "grafico_f1_modelos.png", largura=15.2)
    g.legenda(doc, "Figura 7 – F1 da classe de alta concentração no treino (2024–2025) e em 2026", antes=2)
    g.fonte_tabela(doc, "Fonte: elaborada pelo grupo.")

    g.titulo_fase(doc, "ETAPA 5. AVALIAÇÃO DOS MODELOS (EVALUATION)")
    g.paragrafo(
        doc,
        "As métricas abaixo são as de janeiro a setembro de 2026, janela que não entrou no treino. "
        "Os atributos dessa prova são os de 2025. Precisão, recall e F1 referem-se à classe de alta concentração.",
    )

    titulo_sub(doc, "5.1 Métricas Técnicas de Desempenho")
    g.legenda(doc, "Tabela 9 – Desempenho na janela de teste (janeiro a setembro de 2026)")
    g.adicionar_tabela(
        doc,
        ["Algoritmo / Modelo", "Acurácia", "Precisão (Precision)", "Sensibilidade (Recall)", "F1-Score", "AUC / Curva ROC"],
        [
            ["Baseline majoritária", "0,97", "0,00", "0,00", "0,00", "0,50"],
            ["Baseline de persistência", "0,99", "0,84", "0,78", "0,81", "0,996"],
            ["Árvore de decisão", "0,97", "0,59", "0,76", "0,66", "0,84"],
            ["Regressão logística", "0,88", "0,21", "0,98", "0,35", "0,98"],
            ["Random forest", "0,98", "0,635", "0,816", "0,714", "0,98"],
        ],
        [4.0, 2.0, 2.6, 2.8, 2.2, 2.4],
        tamanho=8,
    )
    g.fonte_tabela(doc, "Fonte: elaborada pelo grupo. Métricas da classe positiva, exceto acurácia e AUC.")
    g.paragrafo(
        doc,
        "A regra de persistência é o melhor F1 (0,81) e a melhor AUC (0,996). A random forest fica "
        "em 0,714, com recall maior (0,816) e precisão menor (0,635). A árvore fica em 0,66. A regressão "
        "logística tem o maior recall (0,98) e a pior precisão (0,21), então o F1 cai para 0,35. "
        "A regra majoritária acerta 0,97 dos logradouros porque quase todos são não prioritários, "
        "e erra os 49 que de fato passaram de uma ocorrência por mês.",
    )
    g.figura(doc, SAIDA_FIG / "grafico_matriz_campeao.png", largura=12.5)
    g.legenda(doc, "Figura 8 – Matriz de confusão da regra de persistência em janeiro–setembro de 2026", antes=2)
    g.fonte_tabela(doc, "Fonte: elaborada pelo grupo.")
    g.paragrafo(
        doc,
        "A matriz da persistência tem 1.430 verdadeiros negativos, 7 falsos positivos, 11 falsos "
        "negativos e 38 verdadeiros positivos. A lista prevista tem 45 logradouros. Desses, 38 "
        "tiveram de fato pelo menos uma ocorrência por mês de janeiro a setembro de 2026. A floresta "
        "acha mais vias quentes, mas inclui alarmes suficientes para perder no F1.",
    )

    titulo_sub(doc, "5.2 Avaliação do Impacto no Negócio e Escolha do Modelo Final")
    g.paragrafo(
        doc,
        "O modelo escolhido é a regra de persistência, pelo critério registrado na etapa 1: maior "
        "F1 da classe de alta concentração na janela não vista. Ela marca o logradouro que já tinha "
        "pelo menos uma ocorrência por mês em 2025. A acurácia não decide: a majoritária chega a "
        "0,97 sem apontar nenhuma via. A floresta sobe o recall de 0,776 para 0,816 e perde precisão, "
        "de 0,844 para 0,635. Pelo F1, a lista simples continua melhor.",
    )
    g.paragrafo(
        doc,
        "Em termos operacionais, a regra entrega uma lista de 45 logradouros para 2026, dos quais "
        "38 se confirmaram entre janeiro e setembro. Isso não reduz sinistro por si. Não há custo de "
        "atendimento na base, então não há estimativa em reais. O que a lista muda é a ordem de "
        "leitura: em vez de abrir 1.486 nomes, a primeira passagem fica nesses 45. Sete vias seguem "
        "no topo em 2024, 2025 e 2026: Kubitschek, Papa João Paulo I, Timóteo Penteado, Jamil João "
        "Zarif, Tiradentes, Otávio Braga de Mesquita e Brigadeiro Faria Lima. A lista não substitui "
        "vistoria, fluxo de tráfego nem decisão de obra. A primeira leitura de campo, em 28/11/2026, "
        "passou por quatro dessas sete vias e também pela Monteiro Lobato. O registro está na seção 6.2.",
    )

    titulo_sub(doc, "5.3 Análise de Erros e Casos Limite")
    g.paragrafo(
        doc,
        "O falso negativo é o logradouro que passou de uma ocorrência por mês em 2026 e ficou de "
        "fora porque em 2025 ainda estava abaixo do corte. Os casos mais claros foram a Rua Landri "
        "Sales (0,58 para 1,78 por mês), a Avenida Julia Gaioli (0,83 para 1,67), a Rua Nossa Senhora "
        "Mãe dos Homens (0,75 para 1,67) e a Rua Dona Tecla (0,92 para 1,44). O custo desse erro é deixar "
        "de fora uma via que acelerou de um ano para o outro.",
    )
    g.paragrafo(
        doc,
        "O falso positivo é o logradouro que passou do corte em 2025 e não sustentou a taxa em 2026. "
        "A Estrada Elenco caiu de 1,92 para 0,67 por mês, a Avenida Jurema de 1,42 para 0,67 e a "
        "Avenida Suplicy de 1,17 para 0,78. O nome “PRES DUTRA”, uma grafia "
        "curta separada de “PRESIDENTE DUTRA”, tinha 1,00 por mês em 2025 e zero em 2026. O custo "
        "desse erro é gastar a primeira leitura numa via que esfriou ou num nome que não se repetiu.",
    )
    g.paragrafo(
        doc,
        "Os dois erros têm peso diferente. Deixar de fora uma via que passou a se repetir adia a "
        "leitura de um trecho ativo. Incluir uma via cujo nome quebrou na base gasta atenção num "
        "artefato de cadastro. Por isso a lista precisa ser lida junto com o nome original, não "
        "só com o escore. Um escore alto com zero ocorrência recente pede checagem de grafia antes "
        "de qualquer leitura de campo.",
    )

    g.titulo_fase(doc, "ETAPA 6. IMPLANTAÇÃO, CARGA EXTENSIONISTA E CONCLUSÃO (DEPLOYMENT)")

    titulo_sub(doc, "6.1 Estratégia de Implantação do Modelo")
    g.paragrafo(
        doc,
        "A entrega é um lote, não uma API. O script modelagem.py lê os CSV mensais, refaz a "
        "limpeza, monta o perfil do logradouro e grava as métricas e as figuras em saida/. O "
        "produto para quem vai usar a lista é este relatório, com a ordenação e a matriz da "
        "janela já encerrada. Quando o Infosiga publicar um mês novo, por volta do dia 15, o "
        "mesmo script pode ser rodado de novo. Não há serviço em produção, painel nem conta de "
        "usuário. O grupo não opera centro de controle.",
    )

    titulo_sub(doc, "6.2 Relatório de Carga Extensionista e Impacto na Sociedade")
    g.paragrafo(
        doc,
        "A escuta foi feita no sábado 28/11/2026, de carro, na calçada. As fichas foram gravadas "
        "no aplicativo Query Hunters — escuta na via, com os dez logradouros do recorte urbano. "
        "A abordagem lida para a pessoa foi: alunos da Faculdade Impacta, cinco perguntas, "
        "cerca de dois minutos, sem nome, com liberdade de parar. Só entrou resposta de adulto. "
        "Aceite e recusa ficaram registrados no aplicativo. Em cada parada a orientação era um "
        "pedestre e um motorista, duas "
        "fotos da calçada e um vídeo de 20 a 30 segundos, sem rosto reconhecível e sem placa. "
        "Se duas pessoas seguidas recusassem, a orientação era seguir para a parada seguinte.",
    )
    g.paragrafo(
        doc,
        "O grupo percorreu cinco dos dez logradouros previstos, entre 8h22 e 12h14. A primeira "
        "parada foi a Estrada Presidente Juscelino Kubitschek de Oliveira, no ponto de ônibus do "
        "Shopping Bonsucesso e numa travessa na altura do número 945. Em seguida, a Avenida Papa "
        "João Paulo I, nos números 2751 e 2826. Depois, a Avenida Monteiro Lobato, na altura do "
        "número 734; a Avenida Tiradentes, na altura do número 1558; e a Avenida Doutor Timóteo "
        "Penteado, no número 2259. Ficaram sem ficha a parada do posto na Papa João Paulo I 2339 "
        "(trecho da Presidente Dutra), a Avenida Guarulhos, a Avenida Otávio Braga de Mesquita, "
        "a Rua Jamil João Zarif e a Avenida Brigadeiro Faria Lima. Das sete vias que permanecem "
        "no topo em 2024, 2025 e 2026, quatro entraram na escuta: Kubitschek, Papa João Paulo I, "
        "Tiradentes e Timóteo Penteado. A Monteiro Lobato também entrou. Jamil João Zarif, Otávio "
        "Braga de Mesquita e Brigadeiro Faria Lima ficaram de fora.",
    )
    g.paragrafo(
        doc,
        "Saíram 18 fichas: 10 pessoas aceitaram e 8 recusaram. Quem aceitou era adulto. Oito eram "
        "pedestres e dois eram motoristas, um na Kubitschek e outro na Papa João Paulo I. Na "
        "Monteiro Lobato, na Tiradentes e na Timóteo Penteado a resposta ficou só com pedestre. "
        "Seis passam no trecho todo dia e quatro, algumas vezes por semana. Ninguém marcou uso "
        "mensal ou raro. O céu estava fechado; a partir da Papa João Paulo I o asfalto aparece "
        "molhado nas fotos.",
    )
    g.legenda(doc, "Tabela 10 – Escuta de 28/11/2026, por logradouro")
    g.adicionar_tabela(
        doc,
        ["Logradouro", "Fichas", "Aceites", "Parece seguro", "Já viu sinistro", "Principal problema"],
        [
            [
                "Estrada Pres. J. Kubitschek",
                "4",
                "3",
                "Não (2); mais ou menos (1)",
                "3 em 3",
                "Sinal, luz ou visibilidade (2); motos (1)",
            ],
            [
                "Av. Papa João Paulo I",
                "4",
                "3",
                "Não (3)",
                "3 em 3",
                "Sinal, luz ou visibilidade (2); velocidade (1)",
            ],
            [
                "Av. Monteiro Lobato",
                "4",
                "2",
                "Mais ou menos (2)",
                "1 em 2",
                "Faixa ou travessia (2)",
            ],
            [
                "Av. Tiradentes",
                "3",
                "1",
                "Mais ou menos (1)",
                "1 em 1",
                "Faixa ou travessia (1)",
            ],
            [
                "Av. Dr. Timóteo Penteado",
                "3",
                "1",
                "Mais ou menos (1)",
                "1 em 1",
                "Imprudência do motorista (1)",
            ],
            [
                "Total",
                "18",
                "10",
                "Não (5); mais ou menos (5)",
                "9 em 10",
                "Sinal, luz ou visibilidade (4)",
            ],
        ],
        [3.5, 1.4, 1.5, 3.3, 2.3, 4.0],
        tamanho=8,
    )
    g.fonte_tabela(doc, "Fonte: fichas da escuta Query Hunters, 28 nov. 2026 (QUERY HUNTERS, 2026).")
    g.paragrafo(
        doc,
        "Nenhuma das dez pessoas marcou o trecho como seguro, e ninguém marcou “já sofri”. Nove "
        "marcaram “já vi”. A única resposta “não” para sinistro visto foi de um pedestre na "
        "Monteiro Lobato, que mesmo assim apontou falta de faixa ou travessia. A ajuda mais "
        "pedida foi faixa ou semáforo (4), depois reduzir velocidade ou fiscalizar (3), espaço "
        "separado para moto ou bicicleta (2) e organização do trecho (1), texto livre de um "
        "pedestre na Papa João Paulo I. A opção “iluminação” não foi marcada. Quem apontou falta "
        "de sinal, luz ou visibilidade escolheu faixa ou semáforo, redução de velocidade, espaço "
        "para moto ou organização. A pergunta do problema junta sinal, luz e visibilidade numa "
        "frase só, então essa resposta não separa semáforo de poste.",
    )
    g.paragrafo(
        doc,
        "Os dois motoristas, na Kubitschek e na Papa João Paulo I, deram a mesma combinação: "
        "passam todo dia, o trecho não parece seguro, já viram sinistro, o problema é falta de "
        "sinal, luz ou visibilidade, e o que ajudaria mais é faixa ou semáforo. Na Kubitschek, "
        "os pedestres dividiram a leitura entre falta de sinal e motos. Na Monteiro Lobato as "
        "duas respostas coincidiram em faixa ou travessia e em faixa ou semáforo. Na Timóteo "
        "Penteado o pedestre escreveu “imprudência do motorista” e pediu redução de velocidade "
        "ou fiscalização.",
    )
    g.paragrafo(
        doc,
        "Quatro trechos têm foto e vídeo da calçada. A Kubitschek e a Papa João Paulo I têm dois "
        "pares de fotos cada; a Monteiro Lobato e a Timóteo Penteado têm um par. A Tiradentes "
        "ficou sem foto e sem vídeo: houve duas recusas antes da única resposta, e a ficha aceita "
        "não levou anexo. "
        "Os vídeos duram 27 s na Kubitschek, 26 s na Papa João Paulo I, 20 s na Monteiro Lobato "
        "e 28 s na Timóteo Penteado. Eles ficam na pasta pesquisa_campo, com o identificador da "
        "ficha, e não foram embutidos neste arquivo. As figuras 9 a 12 mostram uma foto de cada "
        "trecho que tem imagem. As outras seis fotos estão na mesma pasta.",
    )
    g.figura(doc, FOTOS / "QH-20261128-082229-852F48_foto-2.jpg", largura=8.2)
    g.legenda(
        doc,
        "Figura 9 – Estrada Presidente Juscelino Kubitschek de Oliveira, ponto de ônibus do "
        "Shopping Bonsucesso, 28/11/2026. Calçada estreita e moto circulando junto aos carros",
        antes=2,
    )
    g.figura(doc, FOTOS / "QH-20261128-102111-9F457A_foto-2.jpg", largura=8.2)
    g.legenda(
        doc,
        "Figura 10 – Avenida Papa João Paulo I, altura do número 2826, 28/11/2026. Marca de "
        "50 km/h e faixas de conversão, com o asfalto molhado",
        antes=2,
    )
    g.figura(doc, FOTOS / "QH-20261128-105720-35483A_foto-1.jpg", largura=8.2)
    g.legenda(
        doc,
        "Figura 11 – Avenida Monteiro Lobato, altura do número 734, 28/11/2026. Calçada "
        "irregular e faixa de pedestres ao fundo",
        antes=2,
    )
    g.figura(doc, FOTOS / "QH-20261128-120311-4C3751_foto-2.jpg", largura=8.2)
    g.legenda(
        doc,
        "Figura 12 – Avenida Doutor Timóteo Penteado, número 2259, 28/11/2026. Faixa de "
        "ônibus junto à calçada do comércio",
        antes=2,
    )
    g.paragrafo(
        doc,
        "O que essas imagens e respostas acrescentam é a leitura de quem usa o trecho, no dia "
        "da visita. Na Kubitschek, duas das três pessoas marcaram “não” e uma “mais ou menos”; "
        "as três já tinham visto sinistro. Na Papa João Paulo I as três marcaram “não” e as "
        "três já tinham visto sinistro. Na Monteiro Lobato e na "
        "Tiradentes o problema nomeado foi a travessia. Na Timóteo Penteado, a conduta de quem "
        "dirige. Nada disso entra no CSV do Infosiga. O modelo ordena a repetição do registro. "
        "A escuta diz como o trecho foi percebido por dez adultos, num sábado de manhã.",
    )
    g.paragrafo(
        doc,
        "O alcance fica explícito. São dez respostas em cinco vias, com oito recusas. Quem "
        "recusou não entra na conta de “parece seguro”. A amostra não representa Guarulhos, nem "
        "quem passa à noite, nem motorista nas três vias em que só o pedestre aceitou. Chuva a "
        "partir da segunda parada muda a cena da foto e pode mudar quem para para responder. "
        "A escuta não mede fluxo, não confirma a causa do sinistro e não altera o F1 de 0,81. "
        "Ela responde a pergunta 6 e a hipótese H6 dentro desse limite.",
    )
    g.paragrafo(
        doc,
        "O que a entrega continua oferecendo à leitura pública é a concentração calculada com "
        "dado aberto: 10.631 registros urbanos de 2024 a setembro de 2026, as vias que se "
        "repetem no topo dos três anos e uma lista de 45 nomes, com 38 acertos, 7 alarmes e 11 "
        "vias quentes deixadas de fora. A escuta de 28/11/2026 é o primeiro uso dessa ordem: "
        "olhar o trecho e ouvir quem passa, sem obra, campanha ou atendimento. Visita a uma "
        "organização parceira segue sem registro.",
    )

    titulo_sub(doc, "6.3 Storytelling e Apresentação Executiva dos Resultados")
    g.paragrafo(
        doc,
        "A narrativa para quem não vai abrir o código cabe em quatro passos. Primeiro: de 2024 a "
        "2026 os sinistros urbanos de Guarulhos continuam concentrados, e sete vias permanecem no "
        "topo nos três anos. Segundo: sábado e fim de tarde aumentam a quantidade, e a gravidade "
        "acompanha mais a motocicleta do que o relógio. Terceiro: a taxa do ano anterior já diz "
        "quem vai continuar acima de uma ocorrência por mês; essa regra acerta melhor do que árvore, "
        "regressão logística e random forest. Quarto: a lista é um ponto de partida para olhar o "
        "trecho. Em 28/11/2026 essa olhada foi feita em cinco vias. Quem respondeu não chamou o "
        "trecho de seguro, e o problema que a pessoa nomeia, travessia, sinal, velocidade, moto "
        "ou conduta de quem dirige, não está nas colunas do modelo. O nome da via, na base, às "
        "vezes muda, como no caso da Presidente Dutra entre 2024 e 2025.",
    )

    titulo_sub(doc, "6.4 Plano de Monitoramento, Governança e Próximos Passos")
    g.paragrafo(
        doc,
        "Cada mês novo do Infosiga deve ser baixado de novo, porque o órgão revisa lançamento. "
        "Antes de retreinar, convém olhar três sinais: quantos registros seguem sem ponto depois "
        "do pipeline, hoje 157 em 10.631; se os logradouros do topo continuam com o mesmo nome; e se o F1 "
        "da regra de persistência, num ano ainda não usado, se mantém perto de 0,81. Queda forte "
        "do F1 ou sumiço de um nome que tinha dezenas de registros indica quebra de cadastro, não "
        "necessariamente mudança de risco. O retreino faz sentido quando houver um ano novo de "
        "atributos e um ano novo de alvo, no mesmo desenho. Não faz sentido recalcular o corte de "
        "1 ocorrência por mês olhando o período que se quer prever.",
    )
    g.paragrafo(
        doc,
        "Os passos que ficaram fora deste ciclo são os anos de 2015 a 2018, porque o cadastro é "
        "sobretudo de sinistro fatal, o arquivo de outubro de 2026, as tabelas de pessoas e de "
        "veículos do Infosiga e um dado público de fluxo, se ele existir. Setembro de 2026 já "
        "entrou. A escuta de 28/11/2026 cobriu cinco logradouros. Ficaram sem ficha a Avenida "
        "Guarulhos, a Avenida Otávio Braga de Mesquita, a Rua Jamil João Zarif, a Avenida "
        "Brigadeiro Faria Lima e o ponto da Papa João Paulo I no posto da Dutra. A Tiradentes "
        "tem resposta e não tem foto. Também não houve visita a uma organização. Com fluxo, a "
        "pergunta pode deixar de ser contagem e passar a taxa por quem passa. Sem fluxo, o "
        "vocabulário correto continua sendo concentração de registros.",
    )

    titulo_sub(doc, "6.5 Conclusões Gerais e Lições Aprendidas")
    g.paragrafo(
        doc,
        "O ciclo fechou uma resposta limitada e reproduzível. Os registros urbanos de Guarulhos "
        "se concentram nas mesmas vias em 2024, 2025 e 2026, o calendário muda o volume mais do "
        "que a gravidade, e a regra que repete quem já passava de uma ocorrência por mês chega a "
        "F1 0,81 em 2026, contra 0,00 da regra que não marca ninguém e 0,714 da random forest. A "
        "floresta não memoriza o treino, mas também não melhora a lista. A regra simples não "
        "antecipa a via que dispara sem histórico, nem distingue queda de sinistro de mudança de grafia.",
    )
    g.paragrafo(
        doc,
        "A lição técnica foi alargar a série antes de cravar o algoritmo. Com oito meses, a floresta "
        "parecia um pouco melhor do que repetir o bimestre anterior. Com 2024 e 2025 na mão, a "
        "repetição do ano anterior passa à frente. O corte de uma ocorrência por mês manteve a "
        "classe como minoria, agora em torno de 3%. A lição de trabalho foi separar o que a base "
        "sustenta do que dez pessoas na calçada conseguem responder. A lista e a conta continuam "
        "sendo a contribuição reproduzível. A escuta de 28/11/2026 acrescenta que, nas cinco vias "
        "visitadas, quem aceitou falar não chamou o trecho de seguro e, em nove de dez casos, já "
        "tinha visto um sinistro ali. Quatro logradouros previstos ficaram sem ficha, e não houve "
        "visita a uma organização.",
    )


def montar():
    doc = Document()
    secao = doc.sections[0]
    secao.page_width = Cm(21.0)
    secao.page_height = Cm(29.7)
    secao.left_margin = Cm(3)
    secao.right_margin = Cm(2)
    secao.top_margin = Cm(3)
    secao.bottom_margin = Cm(2)
    secao.header_distance = Cm(1.25)
    secao.footer_distance = Cm(1.25)
    secao.different_first_page_header_footer = True

    normal = doc.styles["Normal"]
    normal.font.name = g.FONTE
    normal.font.size = Pt(12)
    normal.font.color.rgb = RGBColor(0, 0, 0)
    pf = normal.paragraph_format
    pf.line_spacing = 1.5
    pf.space_after = Pt(6)
    pf.space_before = Pt(0)

    for nome in ("Heading 1", "Heading 2"):
        g.configurar_estilo(doc.styles[nome], 12, True)

    cab = secao.header.paragraphs[0]
    cab.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    cab.paragraph_format.first_line_indent = Cm(0)
    cab.paragraph_format.space_after = Pt(0)
    run = cab.add_run("Query Hunters  |  Entrega final  |  ")
    g.fonte_run(run, 10)
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    run_b = cab.add_run()
    run_b._r.append(fld_begin)
    run_i = cab.add_run()
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    run_i._r.append(instr)
    run_s = cab.add_run()
    sep = OxmlElement("w:fldChar")
    sep.set(qn("w:fldCharType"), "separate")
    run_s._r.append(sep)
    run_n = cab.add_run("1")
    g.fonte_run(run_n, 10)
    run_e = cab.add_run()
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run_e._r.append(end)

    capa(doc)

    titulo = g.paragrafo(
        doc, "SUMÁRIO", tamanho=12, negrito=True, centro=True, recuo=False, antes=0, depois=12
    )
    titulo.paragraph_format.page_break_before = True
    bloco = g.paragrafo(doc, recuo=False, antes=0, depois=0)
    bloco.alignment = WD_ALIGN_PARAGRAPH.LEFT
    g.sumario(bloco)

    preencher(doc)
    referencias(doc)

    ajustes = doc.settings.element
    atualizar = OxmlElement("w:updateFields")
    atualizar.set(qn("w:val"), "true")
    ajustes.append(atualizar)

    doc.core_properties.title = (
        "Entrega final CRISP-DM: concentração de sinistros em vias urbanas de Guarulhos"
    )
    doc.core_properties.author = "Query Hunters"
    doc.core_properties.subject = "Data Project: Modeling & Implementation"
    doc.core_properties.language = "pt-BR"
    doc.core_properties.category = "Entrega final"

    doc.save(ARQUIVO)
    print(ARQUIVO)


if __name__ == "__main__":
    montar()
