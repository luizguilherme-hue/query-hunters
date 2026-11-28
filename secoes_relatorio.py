"""Seções 1 a 17 do relatório, na ordem do modelo da disciplina."""

from pathlib import Path

import gerar_relatorio as g

SAIDA = Path(r"D:\CRISP-DM\saida")


def preencher(doc):
    intro = g.paragrafo(
        doc,
        "Este relatório segue as 17 seções do modelo da disciplina e cobre as duas primeiras etapas "
        "do CRISP-DM: entendimento do negócio e entendimento dos dados. O tema do grupo é a previsão "
        "de zonas de risco de acidentes nas vias urbanas de Guarulhos/SP. A visita aos trechos e o "
        "questionário ainda não foram feitos. Deixamos essa parte nos objetivos e nos próximos passos.",
        recuo=False,
    )
    intro.paragraph_format.page_break_before = True
    g.paragrafo(
        doc,
        "Entendimento do negócio (fase 1 do CRISP-DM)",
        negrito=True,
        recuo=False,
        antes=8,
        depois=4,
    )

    g.titulo_secao(doc, "1 Informações Gerais do Projeto")
    g.item(
        doc,
        "Tema do projeto: mobilidade urbana — previsão de zonas de risco de acidentes em vias urbanas de Guarulhos/SP.",
    )
    g.item(
        doc,
        "Número do grupo: Query Hunters. Na lista de grupos da disciplina aparece o nome, sem um número separado.",
    )
    g.item(
        doc,
        "A quem interessa esse projeto: principalmente quem circula pelas vias urbanas de Guarulhos. Também interessa quem discute segurança viária usando dado público.",
    )
    g.item(
        doc,
        "Público impactado: pedestres, ciclistas, motociclistas, motoristas de veículos leves, usuários do transporte coletivo, moradores e comerciantes dos trechos analisados.",
    )

    g.titulo_secao(doc, "2 Contexto de Negócio")
    g.paragrafo(
        doc,
        "O tema do grupo é mobilidade urbana em Guarulhos. No dia a dia, pedestre, ciclista, "
        "motociclista, motorista e passageiro de ônibus usam as mesmas vias. O problema que queremos "
        "estudar é o sinistro de trânsito nesse deslocamento.",
    )
    g.subtitulo(doc, "Cliente")
    g.paragrafo(
        doc,
        "O modelo pede o cliente do projeto. Não temos empresa contratante. Tratamos como cliente "
        "quem usa a via e pode ser atingido pelo sinistro: pedestre, ciclista, motociclista, "
        "motorista, passageiro, morador e comerciante do trecho. A conversa com essa pessoa, por "
        "questionário, fica na carga extensionista, descrita no final.",
    )
    g.subtitulo(doc, "Área de negócio envolvida")
    g.paragrafo(
        doc,
        "Segurança viária. Não mexemos em sinalização nem em circulação. Com a base do Infosiga, "
        "o que dá para fazer agora é mostrar onde os sinistros registrados se concentram.",
    )
    g.subtitulo(doc, "Processo de negócio relacionado")
    g.paragrafo(
        doc,
        "O processo que aparece na base é o registro do sinistro e a publicação desse registro. "
        "Bombeiros, Polícia Civil, Polícia Militar e Polícia Rodoviária Federal lançam a ocorrência "
        "no Infosiga-SP, do DETRAN-SP. O DETRAN disponibiliza um CSV por mês.",
    )
    g.subtitulo(doc, "Situação atual do processo")
    g.paragrafo(
        doc,
        "Os arquivos mostram o que já foi lançado. Ainda não temos modelo classificando zona de risco "
        "em Guarulhos. Esta etapa ficou descritiva.",
    )
    g.subtitulo(doc, "Sistemas envolvidos")
    g.paragrafo(
        doc,
        "O sistema de origem é o Infosiga, Sistema de Informações Gerenciais de Sinistros de Trânsito. "
        "A extração usada é o conjunto Eventos de Sinistro, em CSV, no portal Dados Abertos SP.",
    )
    g.subtitulo(doc, "Histórico do problema")
    g.paragrafo(
        doc,
        "Acidente de trânsito não é problema novo no município. O Infosiga publica eventos desde 2015, "
        "mas neste parcial usamos só janeiro a agosto de 2026. Os anos anteriores ficaram para depois.",
    )
    g.subtitulo(doc, "Restrições organizacionais ou operacionais")
    g.paragrafo(
        doc,
        "Trabalhamos só com dado público. Não achamos base de volume de tráfego, então a conta é de "
        "contagem, não de taxa. Também não temos como mudar sinalização. Os órgãos que alimentam o "
        "Infosiga ainda podem corrigir uma linha depois que o arquivo saiu. O que descrevemos, "
        "então, é sinistro registrado, não o risco de cada pessoa que passa na via.",
    )
    g.subtitulo(doc, "Iniciativas anteriores relacionadas")
    g.paragrafo(
        doc,
        "Não entrou neste parcial cadastro de obra, campanha ou mudança de sinalização da prefeitura. "
        "Sem isso, não sabemos quais trechos já foram alterados.",
    )
    g.subtitulo(doc, "Motivações estratégicas para o projeto")
    g.paragrafo(
        doc,
        "A ideia do grupo é deixar visível onde os sinistros se concentram, para usar isso na modelagem "
        "e, depois, na conversa com quem usa a via. A obra em si não faz parte do trabalho.",
    )

    g.titulo_secao(doc, "3 Definição do Problema")
    g.subtitulo(doc, "Problema principal")
    g.paragrafo(
        doc,
        "Queremos identificar, e na modelagem prever, onde há mais sinistros registrados nas vias "
        "urbanas de Guarulhos. Para isso usamos local, dia, hora, tipo de usuário e tipo de sinistro "
        "que vêm na base.",
    )
    g.subtitulo(doc, "Problemas secundários")
    g.item(doc, "A lista original não compara bem os logradouros, e a célula de mapa ainda não foi montada.")
    g.item(doc, "Vários eventos vêm sem coordenada ou sem tipo de sinistro.")
    g.item(doc, "Via com muito movimento gera mais registro, e isso não é a mesma coisa que via mais perigosa.")
    g.item(doc, "Ainda não ouvimos quem usa o trecho.")
    g.subtitulo(doc, "Evidências da existência do problema")
    g.paragrafo(
        doc,
        "De janeiro a agosto de 2026, o Infosiga tem 3.253 sinistros em Guarulhos. Desses, 2.421 são "
        "de vias urbanas. Os dez logradouros com mais casos somam 547 ocorrências, 22,6% desse recorte. "
        "A mediana dos 783 logradouros, depois da padronização do nome, é uma ocorrência.",
    )
    g.subtitulo(doc, "Impactos atuais do problema")
    for texto in [
        "Risco para quem usa a via.",
        "Vítima fatal, grave e leve.",
        "Via interditada e congestionamento depois do acidente.",
        "Morador, comerciante e usuário de ônibus sentem isso na rotina do trecho.",
    ]:
        g.item(doc, texto)
    g.subtitulo(doc, "Quem é afetado pelo problema")
    g.paragrafo(
        doc,
        "Pedestres, ciclistas, motociclistas, ocupantes de carro, ônibus e caminhão, e também moradores "
        "e comerciantes dos corredores com mais casos.",
    )
    g.subtitulo(doc, "Frequência e escala do problema")
    g.paragrafo(
        doc,
        "No recorte urbano a média fica em torno de 303 ocorrências por mês. Abril teve 280 e junho teve "
        "318. O sábado concentra 409 registros (16,9%) e a hora 19 concentra 184 (7,6%). São 60 registros "
        "com vítima fatal, 2,5% do recorte.",
    )
    g.subtitulo(doc, "Como o problema é tratado atualmente")
    g.paragrafo(
        doc,
        "Pelo que a base mostra, o que se faz hoje é registrar o evento depois que ele acontece. "
        "Bombeiros e polícia lançam, e o Infosiga consolida. Nestes arquivos não aparece o que a "
        "fiscalização fez em seguida, nem se houve obra no trecho.",
    )
    g.subtitulo(doc, "Limitações da abordagem atual")
    g.paragrafo(
        doc,
        "Abrir o arquivo mês a mês mostra o evento, mas não organiza onde o volume se repete nem o que "
        "acompanha a gravidade. Também não separa via cheia de via mais perigosa.",
    )

    g.titulo_secao(doc, "4 Objetivo do Projeto")
    g.subtitulo(doc, "Objetivo principal")
    g.paragrafo(
        doc,
        "Nesta etapa, identificar as zonas com mais sinistros registrados nas vias urbanas de Guarulhos. "
        "Na modelagem, tentar prever essas zonas usando local, calendário e a composição do evento.",
    )
    g.subtitulo(doc, "Objetivos secundários")
    for texto in [
        "Ordenar logradouros e, depois, células espaciais pela concentração de ocorrências.",
        "Descrever padrões de dia da semana, hora e turno.",
        "Medir a participação de pedestres, ciclistas, motocicletas e automóveis.",
        "Separar a gravidade registrada e o tipo de registro.",
        "Validar em campo, com observação e questionário, os trechos apontados pelos dados.",
    ]:
        g.item(doc, texto)
    g.subtitulo(doc, "Métricas de sucesso")
    g.paragrafo(
        doc,
        "Nesta fase, consideramos a etapa no caminho se localizarmos a concentração, mostrarmos o que "
        "falta na base e separarmos as variáveis que dá para usar. Na modelagem, o modelo precisa ser "
        "melhor do que uma regra simples que marca toda célula como não prioritária. A comparação usa "
        "precisão, recall e F1-score da classe de maior concentração. Se a saída for probabilidade, "
        "entra a AUC também. Acurácia sozinha não ajuda muito, porque célula de alto volume é minoria.",
    )
    g.subtitulo(doc, "Indicadores quantitativos esperados")
    g.item(doc, "Manter conferível o recorte de 2.421 ocorrências urbanas em Guarulhos, de janeiro a agosto de 2026.")
    g.item(doc, "Entregar o ranking de logradouros e, na preparação, a contagem por célula de cerca de 500 m.")
    g.item(doc, "Anotar a parcela sem coordenada utilizável, hoje 31,9%, para não ler campo vazio como ausência de sinistro.")
    g.item(doc, "Aplicar o questionário nos logradouros de maior volume, começando pelos dez primeiros, antes do relatório final.")
    g.subtitulo(doc, "Critérios de aceitação do projeto")
    for texto in [
        "Os padrões de calendário e de logradouro podem ser repetidos a partir dos CSV públicos.",
        "O dicionário marca o que é entrada e o que entra no alvo.",
        "O modelo, quando existir, fica acima do baseline na classe de alta concentração.",
        "O resultado dá para entender sem ter rodado o treino.",
        "No questionário, a pessoa do trecho diz se aquele ponto também parece inseguro para ela.",
    ]:
        g.item(doc, texto)

    g.titulo_secao(doc, "5 Perguntas Analíticas")
    g.paragrafo(doc, "As perguntas que a análise precisa responder:")
    perguntas = [
        "Quais regiões e logradouros de Guarulhos concentram mais sinistros nas vias urbanas?",
        "Há padrão de dia da semana, hora ou turno?",
        "Quais usuários e veículos aparecem com mais frequência nos registros?",
        "Quais características acompanham as ocorrências de maior gravidade?",
        "Pedestres e motociclistas se concentram em áreas específicas?",
        "É possível prever, melhor do que um baseline, a célula ou o logradouro de maior concentração?",
        "Os locais apontados pelos dados também são percebidos como perigosos por quem usa a via?",
    ]
    for i, texto in enumerate(perguntas, start=1):
        g.pergunta(doc, i, texto)

    g.titulo_secao(doc, "6 Impactos Potenciais do Projeto")
    g.paragrafo(
        doc,
        "Esses impactos dependem da modelagem e da ida a campo, que ainda não aconteceram. Não calculamos "
        "valor em reais nesta etapa. A base não traz custo de atendimento, dano material nem tempo parado.",
    )
    g.subtitulo(doc, "Impactos financeiros")
    g.paragrafo(
        doc,
        "Não calculamos ganho nem custo em reais. A expectativa é indireta: se os trechos com mais "
        "registro forem olhados primeiro, pode cair o número de ocorrências e, junto, o gasto de "
        "socorro e de reparo. Sem o custo de cada ocorrência, essa conta fica para depois.",
    )
    g.subtitulo(doc, "Impactos operacionais")
    g.paragrafo(
        doc,
        "O que esta fase entrega é a lista dos logradouros, já ordenada. Na preparação entra a célula. "
        "Serve para escolher onde olhar travessia, sinalização e movimento. Não serve para decidir "
        "deslocamento de viatura.",
    )
    g.subtitulo(doc, "Impactos estratégicos")
    g.paragrafo(
        doc,
        "A conta pode ser refeita com os mesmos CSV. Isso ajuda a discutir segurança viária em Guarulhos, "
        "mas não substitui plano da prefeitura nem decisão do órgão de trânsito.",
    )
    g.subtitulo(doc, "Impactos em experiência de quem usa a via")
    g.paragrafo(
        doc,
        "Ainda vamos ouvir pedestre, motociclista, motorista, morador ou comerciante nos trechos da lista. "
        "As perguntas estão nos próximos passos, no final do relatório. Até aqui não temos resposta.",
    )
    g.subtitulo(doc, "Impactos regulatórios")
    g.paragrafo(
        doc,
        "O dado usado é público. O projeto não obriga a prefeitura a fazer obra e não muda a função "
        "do DETRAN nem dos órgãos de segurança.",
    )
    g.subtitulo(doc, "Impactos tecnológicos")
    g.paragrafo(
        doc,
        "O fluxo que usamos pode ser repetido: juntar os CSV, filtrar Guarulhos e vias urbanas, "
        "padronizar o nome da rua, marcar coordenada faltando e só depois modelar. Se o Infosiga "
        "corrigir a série, o modelo precisa ser treinado de novo.",
    )

    g.titulo_secao(doc, "7 Riscos e Limitações")
    g.item(doc, "Falta de dados adequados: não temos volume de veículos nem de pedestres. A conta fica em contagem, não em taxa.")
    g.item(doc, "Qualidade insuficiente: 31,9% das ocorrências urbanas estão sem coordenada numérica, e 31,0% sem tipo principal de sinistro.")
    g.item(doc, "Mudança no processo de negócio: se mudar o que entra como notificação ou como sinistro, o alvo muda junto.")
    g.item(doc, "Dependência de sistema externo: a série é do Infosiga e pode ser corrigida depois da publicação.")
    g.item(doc, "Barreira organizacional: o grupo não faz obra nem campanha. Outra pessoa precisa usar o resultado.")
    g.item(doc, "Limitação legal: quem responder o questionário precisa concordar. Alguns trechos não representam Guarulhos.")
    g.item(doc, "Limitação temporal: oito meses de 2026 não fecham o ano e não dão para comparar com anos anteriores.")
    g.item(doc, "Limitação de causalidade: variáveis que aparecem juntas não provam que uma causa a outra.")

    g.titulo_secao(doc, "8 Hipóteses Iniciais")
    for texto in [
        "H1. Os sinistros não se espalham por igual nas vias urbanas de Guarulhos. Poucos logradouros concentram boa parte dos casos.",
        "H2. Dia da semana e hora estão associados a volumes diferentes de ocorrências.",
        "H3. Motocicletas e automóveis têm participação relevante nos registros urbanos.",
        "H4. Pedestres e motociclistas não aparecem na mesma proporção em todos os logradouros.",
        "H5. A gravidade registrada não segue o mesmo padrão espacial e temporal do volume total.",
        "H6. Logradouros de maior volume tendem a ser percebidos como mais inseguros por quem os utiliza.",
        "H7. É possível separar células de alta concentração melhor do que um baseline de classe majoritária, desde que a coordenada e o nome da via sejam tratados.",
    ]:
        g.item(doc, texto)

    g.paragrafo(
        doc,
        "Entendimento dos dados (fase 2 do CRISP-DM)",
        negrito=True,
        recuo=False,
        antes=12,
        depois=4,
    )

    g.titulo_secao(doc, "9 Fontes de Dados")
    g.paragrafo(
        doc,
        "Nesta etapa usamos uma fonte só. As bases de pessoas envolvidas e de veículos, que o Infosiga "
        "também publica, ficam para integrar depois. Ainda não juntamos.",
    )
    g.legenda(doc, "Tabela 1 – Fonte de dados utilizada")
    g.adicionar_tabela(
        doc,
        ["Item", "Registro"],
        [
            ["Nome da base", "Eventos de Sinistro"],
            ["Sistema de origem", "Infosiga-SP, DETRAN-SP"],
            ["Responsável pelo dado", "DETRAN-SP, com lançamento de Bombeiros, Polícia Civil, Polícia Militar e PRF"],
            ["Forma de acesso", "CSV público, separador ponto e vírgula, codificação Latin-1"],
            ["Frequência de atualização", "Arquivo mensal, em geral por volta do dia 15 do mês seguinte"],
            ["Histórico disponível", "Série pública desde 2015; este relatório usa janeiro a agosto de 2026"],
            ["Volume aproximado", "112.953 registros nos oito arquivos; 2.421 no recorte urbano de Guarulhos"],
            ["Sensibilidade", "Dado público governamental, sem identificação de pessoa nesta tabela de eventos"],
        ],
        [5.2, 10.8],
        tamanho=9,
    )
    g.fonte_tabela(doc, "Fonte: elaborada pelo grupo, a partir de Infosiga-SP (SÃO PAULO, 2026).")

    g.titulo_secao(doc, "10 Descrição dos Conjuntos de Dados")
    g.paragrafo(
        doc,
        "Juntamos os arquivos sinistros_01-2026.csv a sinistros_08-2026.csv. Cada um é o mês do Estado "
        "de São Paulo. Na junção dos oito não apareceu id_sinistro repetido.",
    )
    g.legenda(doc, "Tabela 2 – Ficha do conjunto usado no projeto")
    g.adicionar_tabela(
        doc,
        ["Item", "Registro"],
        [
            ["Nome do dataset", "Eventos de sinistro, recorte Guarulhos, vias urbanas, 2026"],
            ["Descrição geral", "Um registro por sinistro, com tempo, local, tipo, envolvidos e gravidade"],
            ["Estrutura", "Oito arquivos CSV de mesmo leiaute, 50 colunas"],
            ["Número de registros", "112.953 no estado; 3.253 em Guarulhos; 2.421 em vias urbanas"],
            ["Número de variáveis", "50"],
            ["Período coberto", "1º de janeiro de 2026 a 31 de agosto de 2026"],
            ["Granularidade", "Evento de sinistro"],
            ["Chave de identificação", "id_sinistro"],
        ],
        [5.2, 10.8],
        tamanho=9,
    )
    g.fonte_tabela(doc, "Fonte: elaborada pelo grupo, a partir de Infosiga-SP (SÃO PAULO, 2026).")
    g.legenda(doc, "Tabela 3 – Sinistros em Guarulhos por tipo de via (janeiro a agosto de 2026)")
    g.adicionar_tabela(
        doc,
        ["Tipo de via", "Registros", "Participação"],
        [
            ["Vias urbanas", "2.421", "74,4%"],
            ["Estradas e rodovias", "822", "25,3%"],
            ["Não disponível", "10", "0,3%"],
            ["Total", "3.253", "100%"],
        ],
        [8.0, 4.0, 4.0],
    )
    g.fonte_tabela(doc, "Fonte: elaborada pelo grupo, a partir de Infosiga-SP (SÃO PAULO, 2026).")
    g.paragrafo(
        doc,
        "O trabalho fica nas 2.421 vias urbanas. Olhando só agosto, Guarulhos tinha 440 sinistros, "
        "313 em via urbana. Agosto não substitui os outros meses. Ele é uma das linhas da Tabela 4.",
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
            ["Total", "2.421"],
        ],
        [10.0, 6.0],
    )
    g.fonte_tabela(doc, "Fonte: elaborada pelo grupo, a partir de Infosiga-SP (SÃO PAULO, 2026).")

    g.titulo_secao(doc, "11 Dicionário de Dados Inicial")
    g.paragrafo(
        doc,
        "A Tabela 5 lista as 50 colunas do arquivo de eventos. O alvo ainda não existe pronto na base. "
        "Vamos montar uma classe de concentração, por logradouro ou por célula, na preparação. A coluna "
        "Alvo diz se a variável pode entrar nessa classe. O resto é identificador ou informação de apoio. "
        "Quantidade em branco foi lida como zero. Nos subtipos, S significa que aquele subtipo ocorreu.",
    )
    linhas = [
        ["id_sinistro", "Texto", "Código único do evento", "Não"],
        ["tipo_registro", "Categórica", "Notificação, sinistro não fatal ou sinistro fatal", "Sim"],
        ["data_sinistro", "Data", "Dia do evento, no formato dd/mm/aaaa", "Não"],
        ["ano_sinistro", "Inteiro", "Ano. No recorte, sempre 2026", "Não"],
        ["mes_sinistro", "Inteiro", "Mês, de 1 a 8 neste relatório", "Não"],
        ["dia_sinistro", "Inteiro", "Dia do mês, de 1 a 31", "Não"],
        ["hora_sinistro", "Hora", "Hora e minuto do evento", "Não"],
        ["ano_mes_sinistro", "Texto", "Ano e mês, no formato ano/mês", "Não"],
        ["dia_da_semana", "Categórica", "Segunda-feira a domingo. Confere com a data em todo o recorte", "Não"],
        ["turno", "Categórica", "Madrugada, manhã, tarde ou noite", "Não"],
        ["logradouro", "Texto", "Nome da via. Pode vir cortado em 50 caracteres", "Não"],
        ["numero_logradouro", "Numérico", "Número na via, com casa decimal. Não usar como posição exata", "Não"],
        ["tipo_via", "Categórica", "Vias urbanas, estradas e rodovias ou não disponível", "Não"],
        ["tipo_local", "Categórica", "Público, privado, não disponível ou em branco", "Não"],
        ["latitude", "Numérico", "Grau, com vírgula decimal. Pode faltar", "Não"],
        ["longitude", "Numérico", "Grau, com vírgula decimal. Pode faltar", "Não"],
        ["cod_ibge", "Código", "Código IBGE do município", "Não"],
        ["municipio", "Texto", "Município. Guarulhos no recorte", "Não"],
        ["regiao_administrativa", "Texto", "Região administrativa do Estado", "Não"],
        ["administracao", "Texto", "Órgão que administra a via", "Não"],
        ["conservacao", "Texto", "Órgão responsável pela conservação", "Não"],
        ["circunscricao", "Categórica", "Circunscrição da via", "Não"],
        ["tp_sinistro_primario", "Categórica", "Colisão, atropelamento, choque, outros ou não disponível", "Não"],
        ["qtd_pedestre", "Inteiro", "Pedestres envolvidos. Branco = 0. Unidade: pessoa", "Não"],
        ["qtd_bicicleta", "Inteiro", "Bicicletas envolvidas. Branco = 0", "Não"],
        ["qtd_motocicleta", "Inteiro", "Motocicletas envolvidas. Branco = 0", "Não"],
        ["qtd_automovel", "Inteiro", "Automóveis envolvidos. Branco = 0", "Não"],
        ["qtd_onibus", "Inteiro", "Ônibus envolvidos. Branco = 0", "Não"],
        ["qtd_caminhao", "Inteiro", "Caminhões envolvidos. Branco = 0", "Não"],
        ["qtd_veic_outros", "Inteiro", "Outros veículos. Branco = 0", "Não"],
        ["qtd_veic_nao_disponivel", "Inteiro", "Veículos sem classe. Branco = 0", "Não"],
        ["qtd_gravidade_fatal", "Inteiro", "Vítimas fatais. Branco = 0. Unidade: pessoa", "Sim"],
        ["qtd_gravidade_grave", "Inteiro", "Vítimas graves. Branco = 0", "Sim"],
        ["qtd_gravidade_leve", "Inteiro", "Vítimas leves. Branco = 0", "Sim"],
        ["qtd_gravidade_ileso", "Inteiro", "Pessoas ilesas informadas. Branco = 0", "Sim"],
        ["qtd_gravidade_nao_disponivel", "Inteiro", "Vítimas sem classe de gravidade. Branco = 0", "Sim"],
        ["tp_sinistro_atrop_pedestre", "Indicador", "S se houve atropelamento de pedestre", "Não"],
        ["tp_sinistro_atrop_vitima_fora_veic", "Indicador", "S se a vítima atropelada estava fora do veículo", "Não"],
        ["tp_sinistro_colisao_frontal", "Indicador", "S se houve colisão frontal", "Não"],
        ["tp_sinistro_colisao_traseira", "Indicador", "S se houve colisão traseira", "Não"],
        ["tp_sinistro_colisao_lateral", "Indicador", "S se houve colisão lateral", "Não"],
        ["tp_sinistro_colisao_transversal", "Indicador", "S se houve colisão transversal", "Não"],
        ["tp_sinistro_colisao_outros", "Indicador", "S se houve outro tipo de colisão", "Não"],
        ["tp_sinistro_choque", "Indicador", "S se houve choque", "Não"],
        ["tp_sinistro_atrop_animal", "Indicador", "S se houve atropelamento de animal", "Não"],
        ["tp_sinistro_capotamento", "Indicador", "S se houve capotamento", "Não"],
        ["tp_sinistro_engavetamento", "Indicador", "S se houve engavetamento", "Não"],
        ["tp_sinistro_tombamento", "Indicador", "S se houve tombamento", "Não"],
        ["tp_sinistro_outros", "Indicador", "S se o subtipo foi classificado como outros", "Não"],
        ["tp_sinistro_nao_disponivel", "Indicador", "S se o subtipo não está disponível", "Não"],
    ]
    g.legenda(doc, "Tabela 5 – Dicionário inicial dos eventos de sinistro")
    linhas = [[nome.replace("_", "_\u200b"), *resto] for nome, *resto in linhas]
    g.adicionar_tabela(
        doc,
        ["Variável", "Tipo", "Unidade, valores e significado", "Alvo"],
        linhas,
        [5.0, 2.1, 7.1, 1.8],
        tamanho=8,
    )
    g.fonte_tabela(doc, "Fonte: elaborada pelo grupo, a partir da estrutura do arquivo Eventos de Sinistro (SÃO PAULO, 2026).")

    g.titulo_secao(doc, "12 Qualidade e Higiene dos Dados")
    g.paragrafo(
        doc,
        "A checagem abaixo usa as 2.421 ocorrências urbanas de Guarulhos. Para cada problema já anotamos "
        "o que pretendemos fazer na preparação. Nenhum desses ajustes apagou evento da parte descritiva "
        "deste relatório.",
    )
    g.legenda(doc, "Tabela 6 – Problemas de qualidade e tratamento previsto")
    g.adicionar_tabela(
        doc,
        ["Verificação", "O que foi encontrado", "Tratamento previsto"],
        [
            ["Valores ausentes", "773 registros sem latitude e longitude numéricas. Tipo principal não disponível em 751. Tipo de local não disponível em 1.250 e em branco em 20.", "Manter o registro, criar indicador de ausência e deixar fora do mapa só quem não tiver coordenada válida."],
            ["Duplicados", "Nenhum id_sinistro repetido nos oito arquivos nem no recorte.", "Seguir usando id_sinistro como chave. Não há exclusão por duplicidade."],
            ["Consistência", "O dia da semana confere com a data nos 2.421 registros. Hora e turno estão preenchidos.", "Calcular a hora a partir de hora_sinistro e usar o dia da semana informado."],
            ["Formatação", "Coordenada com vírgula decimal. Número do logradouro com casa decimal. Nome de via cortado em 50 caracteres e com grafias diferentes, inclusive Kubitscheck e Kubitschek.", "Trocar vírgula por ponto. Padronizar o logradouro antes de contar. Não usar o número como posição."],
            ["Codificação", "Os CSV originais estão em Latin-1. Leitura em outro código quebra acentos e cedilha.", "Ler os arquivos em Latin-1 e gravar a base de trabalho em UTF-8."],
            ["Registros inválidos", "4 coordenadas numéricas caem fora do retângulo aproximado do município. 177 números de logradouro superam 3.475; o máximo é 47.687.", "Marcar coordenada fora da área para revisão. Descartar o número extremo só na geocodificação, sem apagar o sinistro."],
            ["Baixa variabilidade", "No recorte, ano, município e tipo de via não variam. Bicicleta aparece em 40 registros e vítima fatal em 60.", "Não usar ano, município nem tipo de via como preditor dentro do recorte. Manter bicicleta e gravidade, que são raras e relevantes."],
            ["Integração", "Só a tabela de eventos foi usada. Pessoas e veículos do Infosiga ainda não foram ligados pelo id_sinistro.", "Integrar essas bases na preparação, se o identificador for compatível."],
        ],
        [3.2, 6.6, 6.2],
        tamanho=8,
    )
    g.fonte_tabela(doc, "Fonte: elaborada pelo grupo, a partir de Infosiga-SP (SÃO PAULO, 2026).")
    g.paragrafo(
        doc,
        "Quantidade em branco entrou como zero, porque o Infosiga só preenche a contagem quando ela é "
        "positiva. Zero digitado e campo vazio não vão ser tratados como informações diferentes.",
    )

    g.titulo_secao(doc, "13 Análise de Vieses nos Dados")
    g.subtitulo(doc, "Viés de seleção")
    g.paragrafo(
        doc,
        "Só entra o sinistro que chegou no registro oficial. Sem boletim ou notificação, o caso não "
        "aparece. No recorte, 1.199 são sinistro não fatal (49,5%), 1.162 são notificação (48,0%) e "
        "60 são sinistro fatal (2,5%). O modelo vai aprender o evento registrado, não todo deslocamento "
        "da cidade. Por isso o alvo fica como concentração de sinistro registrado.",
    )
    g.subtitulo(doc, "Viés de coleta")
    g.paragrafo(
        doc,
        "Falta bastante coordenada, tipo de sinistro e tipo de local. Das 1.162 notificações, 1.131 não "
        "têm vítima classificada. Se esse vazio for lido como “não teve vítima”, mistura campo em branco "
        "com lesão que realmente não houve. O nome da via também vem cortado e, em alguns casos, com "
        "grafia diferente, o que junta ruas distintas ou separa a mesma rua. Na preparação vamos marcar "
        "o campo ausente, padronizar o logradouro e separar notificação de sinistro com gravidade preenchida.",
    )
    g.subtitulo(doc, "Viés temporal")
    g.paragrafo(
        doc,
        "Usamos oito meses de 2026. Setembro a dezembro e os anos anteriores ficaram de fora, embora o "
        "portal tenha dados desde 2015. O mês varia pouco, de 280 a 318, mas isso não descreve o ano "
        "inteiro. O arquivo também pode ser revisto depois do download. Antes do modelo final a ideia "
        "é puxar mais meses e baixar de novo se a base mudar.",
    )
    g.subtitulo(doc, "Viés de sobrevivência")
    g.paragrafo(
        doc,
        "O que fica no CSV é o lançamento que não foi tirado nem trocado numa revisão. Fatal e grave "
        "tendem a continuar documentados. A notificação, quase metade do recorte, muda com mais facilidade "
        "quando chega um complemento. Não vamos fixar a gravidade de um download só. A extração usada "
        "no modelo vai ter data.",
    )
    g.subtitulo(doc, "Viés de representação")
    g.paragrafo(
        doc,
        "Ficaram de fora 822 sinistros de Guarulhos em estrada e rodovia. Nas vias urbanas, a mediana é "
        "uma ocorrência por logradouro e os dez primeiros somam 22,6%. Sem fluxo, avenida movimentada "
        "parece pior só porque tem mais registro. Por isso falamos em concentração de registros. Taxa "
        "só entra se acharmos dado de fluxo. A visita vai ouvir o trecho visitado, não a cidade inteira.",
    )

    g.titulo_secao(doc, "14 Detecção de Outliers")
    g.paragrafo(
        doc,
        "Usamos o intervalo interquartil: valor acima do terceiro quartil mais uma vez e meia a "
        "distância entre o primeiro e o terceiro. Também olhamos o número do logradouro e a coordenada "
        "com regra de negócio. A Figura 1 é o boxplot do volume por logradouro.",
    )
    g.figura(doc, SAIDA / "grafico_boxplot_logradouro.png", largura=14.5)
    g.legenda(doc, "Figura 1 – Volume de ocorrências por logradouro no recorte urbano de Guarulhos", antes=2)
    g.fonte_tabela(doc, "Fonte: elaborada pelo grupo, a partir de Infosiga-SP (SÃO PAULO, 2026).")
    g.paragrafo(
        doc,
        "A mediana é 1 ocorrência por logradouro e o limite de cima fica em 3,5. Por esse critério, "
        "117 dos 783 logradouros passam do limite. O máximo é 80, na Avenida Papa João Paulo I e na "
        "Estrada Presidente Juscelino Kubitschek de Oliveira. Não parece erro de digitação. É o que "
        "o trabalho quer achar, então esses logradouros continuam na conta, sem cortar no limite.",
    )
    g.paragrafo(
        doc,
        "No evento, o mesmo critério ajuda pouco quando o terceiro quartil é zero. Acontece com pedestre "
        "e com vítima fatal: qualquer valor positivo viraria outlier e sumiria com os 177 registros com "
        "pedestre e os 60 com vítima fatal. Esse corte não entra.",
    )
    g.paragrafo(
        doc,
        "Onde o intervalo faz sentido, há 14 eventos com mais de 2,5 automóveis (máximo 9), 21 com mais "
        "de 2,5 vítimas na soma de leves, graves e fatais (máximo 4) e 1 evento com 3 motocicletas. "
        "O máximo de vítimas fatais num registro é 2. Na preparação vamos conferir se isso cabe num "
        "sinistro com vários envolvidos. Se couber, a contagem fica.",
    )
    g.paragrafo(
        doc,
        "No número do logradouro, 177 valores passam de 3.475 e o máximo é 47.687, o que não cabe em "
        "numeração de via. Três registros não têm número. Não vamos posicionar o acidente por esse "
        "campo. Quando houver posição, ela vem da coordenada. Quatro coordenadas numéricas caem fora "
        "do retângulo aproximado do município e serão revistas antes do mapa.",
    )

    g.titulo_secao(doc, "15 Análise Exploratória de Dados (EDA)")
    g.paragrafo(
        doc,
        "A exploração usa as 2.421 ocorrências urbanas, já filtradas. Abaixo estão o mês, a hora, o dia "
        "da semana, o ranking de logradouros e a correlação entre envolvidos e vítimas. Isso responde "
        "as primeiras perguntas da seção 5.",
    )
    g.subtitulo(doc, "Estatísticas descritivas e análise temporal")
    g.paragrafo(
        doc,
        "A média mensal é 302,6 ocorrências. O menor mês foi abril, com 280, e o maior foi junho, com "
        "318. Na Figura 2 a escala começa em zero, senão essa diferença parece maior do que é.",
    )
    g.figura(doc, SAIDA / "grafico_serie_mensal.png")
    g.legenda(doc, "Figura 2 – Série mensal de ocorrências nas vias urbanas de Guarulhos (2026)", antes=2)
    g.fonte_tabela(doc, "Fonte: elaborada pelo grupo, a partir de Infosiga-SP (SÃO PAULO, 2026).")
    g.paragrafo(
        doc,
        "A hora 19 é o pico diário, com 184 ocorrências. Das 6 às 8 horas há 350 registros (14,5%). "
        "Das 17 às 19 horas há 434 (17,9%). A madrugada, das 0 às 4 horas, fica abaixo de 70 registros "
        "em cada hora. Por turno, a noite tem 812 ocorrências (33,5%), a tarde 743 (30,7%), a manhã "
        "581 (24,0%) e a madrugada 285 (11,8%).",
    )
    g.figura(doc, SAIDA / "grafico_hora.png")
    g.legenda(doc, "Figura 3 – Distribuição das ocorrências por hora do dia", antes=2)
    g.fonte_tabela(doc, "Fonte: elaborada pelo grupo, a partir de Infosiga-SP (SÃO PAULO, 2026).")
    g.figura(doc, SAIDA / "grafico_dia_semana.png")
    g.legenda(doc, "Figura 4 – Distribuição das ocorrências por dia da semana", antes=2)
    g.fonte_tabela(doc, "Fonte: elaborada pelo grupo, a partir de Infosiga-SP (SÃO PAULO, 2026).")
    g.paragrafo(
        doc,
        "O sábado tem 409 ocorrências (16,9%) e a segunda-feira 298 (12,3%). De segunda a quarta-feira "
        "o volume fica em torno de 300. A alta começa na quinta-feira (368), segue na sexta-feira (385) "
        "e chega ao sábado. O domingo tem 353 (14,6%). Quinta-feira, sexta-feira e o fim de semana reúnem "
        "1.515 ocorrências, 62,6% do recorte. Isso combina com a hipótese H2.",
    )
    g.subtitulo(doc, "Segmentação por logradouro")
    g.figura(doc, SAIDA / "grafico_top10_logradouros.png", largura=15.5)
    g.legenda(doc, "Figura 5 – Dez logradouros urbanos com mais ocorrências", antes=2)
    g.fonte_tabela(
        doc,
        "Fonte: elaborada pelo grupo, a partir de Infosiga-SP (SÃO PAULO, 2026). "
        "Os rótulos preservam a grafia da base, sem acento, depois da padronização dos nomes truncados.",
    )
    g.paragrafo(
        doc,
        "Depois da padronização há 783 logradouros. Os dez primeiros somam 547 ocorrências (22,6%). "
        "A Avenida Papa João Paulo I e a Estrada Presidente Juscelino Kubitschek de Oliveira têm 80 "
        "cada uma. Em seguida vêm a Presidente Dutra (63), a Avenida Doutor Timóteo Penteado (57), "
        "a Avenida Monteiro Lobato (50) e a Rua Jamil João Zarif (48). Essa rua aparece no meio das "
        "avenidas, então a concentração não fica só nas vias grandes. Nesse ponto a hipótese H1 se "
        "confirma: a distribuição não é uniforme.",
    )
    g.subtitulo(doc, "Envolvidos, gravidade e correlação")
    g.paragrafo(
        doc,
        "Motocicleta aparece em 872 registros (36,0%) e automóvel em 853 (35,2%). Pedestre aparece em "
        "177 (7,3%) e bicicleta em 40 (1,7%). Isso dá um apoio inicial à hipótese H3. Dos 60 registros "
        "com vítima fatal, 41 também têm motocicleta e 16 têm pedestre. A hipótese H4, sobre esses "
        "usuários se concentrarem em áreas específicas, ainda precisa do mapa. O total sozinho não responde.",
    )
    g.figura(doc, SAIDA / "grafico_correlacao.png", largura=14.2)
    g.legenda(doc, "Figura 6 – Correlação entre hora, fim de semana, envolvidos e vítimas", antes=2)
    g.fonte_tabela(doc, "Fonte: elaborada pelo grupo, a partir de Infosiga-SP (SÃO PAULO, 2026).")
    g.paragrafo(
        doc,
        "A correlação mais alta com o número de vítimas é a quantidade de motocicletas (0,64), depois "
        "automóveis (0,45) e pedestres (0,24). Hora e fim de semana ficam perto de zero, entre −0,05 e "
        "0,02, tanto para vítimas em geral quanto para vítimas fatais. O dia e a hora mudam a quantidade "
        "de ocorrências. Não mudam, sozinhos, a gravidade média. Também tem um efeito de composição: "
        "evento com mais veículos tende a ter mais gente lançada na gravidade. Não dá para ler isso como causa.",
    )

    g.titulo_secao(doc, "16 Principais Descobertas Iniciais")
    g.item(doc, "Os casos não se espalham: mediana de 1 ocorrência por logradouro, e 22,6% do volume nos dez primeiros.")
    g.item(doc, "De mês para mês muda pouco. Na semana e na hora muda mais. Os picos que achamos foram sábado e 19 horas.")
    g.item(doc, "Motocicleta e automóvel são os mais frequentes. Pedestre e bicicleta aparecem menos, mas estão nos registros fatais, então continuam na análise.")
    g.item(doc, "Hora e fim de semana não acompanham a gravidade. O que mais acompanha o número de vítimas é a quantidade de motocicletas.")
    g.item(doc, "Quase um terço não entra no mapa, por falta de coordenada. Quase um terço também está sem tipo principal de sinistro.")
    g.item(doc, "O intervalo interquartil marca os logradouros de alto volume. Não vamos tratar isso como erro de digitação.")
    g.item(doc, "Sem fluxo de tráfego, a lista mostra onde o registro se acumula. Não mostra o risco de cada pessoa que passa.")

    g.titulo_secao(doc, "17 Implicações para as Próximas Etapas")
    g.subtitulo(doc, "Ajustes necessários no objetivo")
    g.paragrafo(
        doc,
        "Depois de olhar a base, o objetivo de modelagem fica mais específico: prever a concentração "
        "de sinistros registrados, por logradouro ou por célula. Risco de cada pessoa só entra se "
        "conseguirmos dado de fluxo. Até lá, falamos em zona de concentração de registros.",
    )
    g.subtitulo(doc, "Dados adicionais necessários")
    g.item(doc, "Meses restantes de 2026 e anos anteriores do mesmo conjunto, disponíveis desde 2015.")
    g.item(doc, "Tabelas de pessoas e de veículos do Infosiga, ligadas por id_sinistro.")
    g.item(doc, "Fluxo de veículos ou de pedestres, se houver fonte pública, para passar de contagem a taxa.")
    g.item(doc, "Questionário e fotos dos logradouros de maior volume. Ainda não coletados.")
    g.subtitulo(doc, "Variáveis promissoras para modelagem")
    g.paragrafo(
        doc,
        "As que parecem úteis são logradouro padronizado, célula da coordenada, hora, dia da semana, "
        "turno, fim de semana, quantidade de motocicleta, de automóvel e de pedestre, tipo de registro "
        "e gravidade. Ano, município e tipo de via não variam neste recorte, então não ajudam a separar os casos.",
    )
    g.subtitulo(doc, "Transformações de dados necessárias")
    g.item(doc, "Ler Latin-1, unir os meses e filtrar Guarulhos e vias urbanas.")
    g.item(doc, "Converter coordenada, marcar ausência e montar célula apenas quando a coordenada for válida.")
    g.item(doc, "Padronizar logradouro truncado e grafias equivalentes antes de agregar.")
    g.item(doc, "Preencher quantidade em branco com zero e criar indicador de gravidade não informada, para não confundir notificação vazia com ausência de vítima.")
    g.item(doc, "Construir a classe de alta concentração a partir dos logradouros e células de maior volume, sem apagar esses casos.")
    g.subtitulo(doc, "Próximos passos do projeto")
    g.paragrafo(
        doc,
        "Na fase 3 vamos consolidar a base e montar as variáveis. Depois entra um baseline, o modelo "
        "e a comparação por recall e F1-score da classe de alta concentração. Antes do modelo final "
        "ainda falta ampliar a série. Oito meses são pouco.",
    )
    g.paragrafo(
        doc,
        "A parte de extensão fica em paralelo. Vamos aos logradouros com mais casos, começando pelos "
        "dez primeiros, tirar foto do trecho e aplicar um questionário curto com quem passa ou trabalha "
        "ali. A foto mostra o lugar. O questionário é para ver se a pessoa acha o trecho inseguro e se "
        "a lista do Infosiga faz sentido para ela. As perguntas que pensamos são: com que frequência "
        "passa ali; se o trecho parece seguro; se já viu ou sofreu acidente no local; qual é o principal "
        "problema; e o que ajudaria mais. A pessoa precisa concordar em responder, e não vamos pedir "
        "nome. Neste relatório ainda não há resposta coletada.",
    )
