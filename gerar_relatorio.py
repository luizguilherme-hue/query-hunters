"""Gera o relatório parcial padronizado (ABNT) do projeto Query Hunters."""

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BASE = Path(r"D:\CRISP-DM")
FIG_DIA = BASE / "saida" / "grafico_dia_semana.png"
FIG_TOP = BASE / "saida" / "grafico_top10_logradouros.png"
SAIDA = BASE / "Relatorio_Parcial_Query_Hunters.docx"

FONTE = "Times New Roman"
PRETO = RGBColor(0, 0, 0)


def fonte_run(run, tamanho=12, negrito=False, italico=False):
    run.font.name = FONTE
    run.font.size = Pt(tamanho)
    run.bold = negrito
    run.italic = italico
    run.font.color.rgb = PRETO
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for atributo in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(atributo), FONTE)
    lang = rpr.find(qn("w:lang"))
    if lang is None:
        lang = OxmlElement("w:lang")
        rpr.append(lang)
    lang.set(qn("w:val"), "pt-BR")
    lang.set(qn("w:eastAsia"), "pt-BR")


def configurar_estilo(estilo, tamanho, negrito=False, caixa=None):
    estilo.font.name = FONTE
    estilo.font.size = Pt(tamanho)
    estilo.font.bold = negrito
    estilo.font.italic = False
    estilo.font.color.rgb = PRETO
    rpr = estilo.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for atributo in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(atributo), FONTE)
    pf = estilo.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(12)
    pf.space_after = Pt(6)
    pf.first_line_indent = Cm(0)
    pf.keep_with_next = True
    if caixa:
        rpr.append(OxmlElement("w:b")) if negrito else None


def paragrafo(doc, texto="", *, tamanho=12, negrito=False, italico=False, centro=False,
              recuo=True, antes=0, depois=6, entrelinha=1.5, manter_com_proximo=False):
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER if centro else WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = par.paragraph_format
    pf.line_spacing = entrelinha
    pf.space_before = Pt(antes)
    pf.space_after = Pt(depois)
    pf.first_line_indent = Cm(0) if centro or not recuo else Cm(1.25)
    pf.keep_with_next = manter_com_proximo
    if texto:
        run = par.add_run(texto)
        fonte_run(run, tamanho, negrito, italico)
    return par


def trechos(doc, partes, *, centro=False, recuo=True, antes=0, depois=6, tamanho=12,
            entrelinha=1.5, manter_com_proximo=False):
    par = paragrafo(
        doc, centro=centro, recuo=recuo, antes=antes, depois=depois,
        entrelinha=entrelinha, manter_com_proximo=manter_com_proximo,
    )
    for texto, negrito, italico in partes:
        run = par.add_run(texto)
        fonte_run(run, tamanho, negrito, italico)
    return par


def titulo_fase(doc, texto):
    par = doc.add_heading(texto, level=1)
    par.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = par.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(0)
    pf.space_after = Pt(12)
    pf.first_line_indent = Cm(0)
    pf.keep_with_next = True
    pf.page_break_before = True
    for run in par.runs:
        fonte_run(run, 12, True)
    return par


def titulo_secao(doc, texto):
    par = doc.add_heading(texto, level=1)
    par.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = par.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(12)
    pf.space_after = Pt(6)
    pf.first_line_indent = Cm(0)
    pf.keep_with_next = True
    for run in par.runs:
        fonte_run(run, 12, True)
    return par


def subtitulo(doc, texto):
    return paragrafo(doc, texto, negrito=True, recuo=False, antes=8, depois=4, manter_com_proximo=True)


def item(doc, texto):
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = par.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(0)
    pf.space_after = Pt(2)
    pf.left_indent = Cm(1.75)
    pf.first_line_indent = Cm(-0.5)
    run = par.add_run("•  " + texto)
    fonte_run(run, 12)
    return par


def pergunta(doc, numero, texto):
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = par.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(2)
    pf.space_after = Pt(2)
    pf.left_indent = Cm(1.75)
    pf.first_line_indent = Cm(-0.5)
    run = par.add_run(f"{numero}.  {texto}")
    fonte_run(run, 12)
    return par


def legenda(doc, texto, *, antes=10):
    return paragrafo(
        doc, texto, tamanho=10, negrito=True, recuo=False, centro=False,
        antes=antes, depois=2, entrelinha=1.0, manter_com_proximo=True,
    )


def fonte_tabela(doc, texto):
    return paragrafo(
        doc, texto, tamanho=10, italico=True, recuo=False, antes=2, depois=10, entrelinha=1.0,
    )


def definir_bordas(tabela):
    tbl = tabela._tbl
    tbl_pr = tbl.tblPr
    bordas = tbl_pr.find(qn("w:tblBorders"))
    if bordas is not None:
        tbl_pr.remove(bordas)
    bordas = OxmlElement("w:tblBorders")
    for borda in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{borda}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "4")
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), "666666")
        bordas.append(el)
    tbl_pr.append(bordas)


def pintar(celula, cor):
    tc_pr = celula._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), cor)
    tc_pr.append(shd)


def repetir_cabecalho(linha):
    tr_pr = linha._tr.get_or_add_trPr()
    cab = OxmlElement("w:tblHeader")
    cab.set(qn("w:val"), "true")
    tr_pr.append(cab)


def larguras(tabela, medidas):
    tabela.autofit = False
    tabela.allow_autofit = False
    tbl = tabela._tbl
    tbl_pr = tbl.tblPr
    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    total = sum(medidas)
    tbl_w.set(qn("w:w"), str(int(total * 567)))
    tbl_w.set(qn("w:type"), "dxa")
    grid = tbl.find(qn("w:tblGrid"))
    if grid is not None:
        tbl.remove(grid)
    grid = OxmlElement("w:tblGrid")
    for medida in medidas:
        gc = OxmlElement("w:gridCol")
        gc.set(qn("w:w"), str(int(medida * 567)))
        grid.append(gc)
    tbl.insert(1, grid)
    for linha in tabela.rows:
        for celula, medida in zip(linha.cells, medidas, strict=True):
            celula.width = Cm(medida)
            tc = celula._tc
            tc_pr = tc.get_or_add_tcPr()
            tc_w = tc_pr.find(qn("w:tcW"))
            if tc_w is None:
                tc_w = OxmlElement("w:tcW")
                tc_pr.append(tc_w)
            tc_w.set(qn("w:w"), str(int(medida * 567)))
            tc_w.set(qn("w:type"), "dxa")


def escrever_celula(celula, texto, *, negrito=False, centro=False, tamanho=10):
    celula.text = ""
    par = celula.paragraphs[0]
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER if centro else WD_ALIGN_PARAGRAPH.LEFT
    pf = par.paragraph_format
    pf.space_before = Pt(2)
    pf.space_after = Pt(2)
    pf.line_spacing = 1.0
    pf.first_line_indent = Cm(0)
    run = par.add_run(texto)
    fonte_run(run, tamanho, negrito)


def adicionar_tabela(doc, cabecalho, linhas, medidas, tamanho=10):
    tabela = doc.add_table(rows=1 + len(linhas), cols=len(cabecalho))
    tabela.style = "Table Grid"
    definir_bordas(tabela)
    larguras(tabela, medidas)
    repetir_cabecalho(tabela.rows[0])
    for celula, texto in zip(tabela.rows[0].cells, cabecalho, strict=True):
        escrever_celula(celula, texto, negrito=True, centro=True, tamanho=tamanho)
        pintar(celula, "D9E2F3")
    for i, linha in enumerate(linhas):
        for celula, texto in zip(tabela.rows[i + 1].cells, linha, strict=True):
            centro = texto[:1].isdigit() or texto.endswith("%")
            escrever_celula(celula, texto, centro=centro, negrito=(texto == "Total"), tamanho=tamanho)
            if texto == "Total" or linha[0] == "Total":
                pintar(celula, "F2F2F2")
                for run in celula.paragraphs[0].runs:
                    run.bold = True
    return tabela


def figura(doc, caminho, largura=15.2):
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = par.paragraph_format
    pf.space_before = Pt(6)
    pf.space_after = Pt(2)
    pf.first_line_indent = Cm(0)
    pf.line_spacing = 1.0
    pf.keep_with_next = True
    run = par.add_run()
    run.add_picture(str(caminho), width=Cm(largura))


def sumario(par):
    run1 = par.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    run1._r.append(begin)

    run2 = par.add_run()
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = 'TOC \\o "1-2" \\h \\z \\u'
    run2._r.append(instr)

    run3 = par.add_run()
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    run3._r.append(separate)

    run4 = par.add_run("O sumário é atualizado ao abrir o arquivo no Word.")
    fonte_run(run4, 12)

    run5 = par.add_run()
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run5._r.append(end)


def altura_linha(linha, centimetros):
    tr_pr = linha._tr.get_or_add_trPr()
    altura = OxmlElement("w:trHeight")
    altura.set(qn("w:val"), str(int(centimetros * 567)))
    altura.set(qn("w:hRule"), "exact")
    tr_pr.append(altura)


def alinhar_celula(celula, posicao):
    tc_pr = celula._tc.get_or_add_tcPr()
    alinhamento = OxmlElement("w:vAlign")
    alinhamento.set(qn("w:val"), posicao)
    tc_pr.append(alinhamento)


def escrever_bloco(celula, linhas):
    celula.text = ""
    for indice, (texto, tamanho, negrito, antes) in enumerate(linhas):
        par = celula.paragraphs[0] if indice == 0 else celula.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pf = par.paragraph_format
        pf.space_before = Pt(antes)
        pf.space_after = Pt(0)
        pf.line_spacing = 1.15
        pf.first_line_indent = Cm(0)
        run = par.add_run(texto)
        fonte_run(run, tamanho, negrito)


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
    larguras(tabela, [16])
    blocos = [
        [
            ("FACULDADE IMPACTA DE TECNOLOGIA", 14, True, 0),
            ("Disciplina: Data Project: Modeling & Implementation", 12, False, 16),
            ("Professor: Gilberto Alves Pereira", 12, False, 2),
        ],
        [
            ("RELATÓRIO PARCIAL", 16, True, 0),
            ("Projeto CRISP-DM: fases 1 e 2", 14, True, 10),
            (
                "Mobilidade urbana: previsão de zonas de risco de acidentes "
                "em vias urbanas de Guarulhos/SP",
                12,
                False,
                16,
            ),
            ("Query Hunters", 14, True, 28),
        ],
        [
            ("São Paulo", 12, False, 0),
            ("Outubro de 2026", 12, False, 2),
        ],
    ]
    for linha, bloco, centimetros, posicao in zip(
        tabela.rows, blocos, (5.6, 11.2, 6.0), ("top", "center", "bottom"), strict=True
    ):
        altura_linha(linha, centimetros)
        alinhar_celula(linha.cells[0], posicao)
        escrever_bloco(linha.cells[0], bloco)


def referencias(doc):
    titulo_fase(doc, "REFERÊNCIAS")
    entradas = [
        [
            ("CHAPMAN, Pete et al. ", False, False),
            ("CRISP-DM 1.0: step-by-step data mining guide", True, False),
            (". [S. l.]: SPSS, 2000.", False, False),
        ],
        [
            ("SÃO PAULO (Estado). Departamento Estadual de Trânsito. ", False, False),
            ("Eventos de sinistro", True, False),
            (
                ". São Paulo: Dados Abertos SP, 2026. Disponível em: "
                "https://dadosabertos.sp.gov.br/dataset/eventos-de-sinistro. "
                "Acesso em: 7 out. 2026.",
                False,
                False,
            ),
        ],
        [
            ("SÃO PAULO (Estado). Departamento Estadual de Trânsito. ", False, False),
            ("Infosiga: Sistema de Informações Gerenciais de Sinistros de Trânsito", True, False),
            (
                ". São Paulo, 2026. Disponível em: https://infosiga.detran.sp.gov.br/. "
                "Acesso em: 7 out. 2026.",
                False,
                False,
            ),
        ],
    ]
    for partes in entradas:
        trechos(doc, partes, recuo=False, antes=0, depois=12, entrelinha=1.0)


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
    normal.font.name = FONTE
    normal.font.size = Pt(12)
    normal.font.color.rgb = PRETO
    pf = normal.paragraph_format
    pf.line_spacing = 1.5
    pf.space_after = Pt(6)
    pf.space_before = Pt(0)

    for nome, tamanho in (("Heading 1", 12), ("Heading 2", 12)):
        configurar_estilo(doc.styles[nome], tamanho, True)

    cab = secao.header.paragraphs[0]
    cab.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    cab.paragraph_format.first_line_indent = Cm(0)
    cab.paragraph_format.space_after = Pt(0)
    run = cab.add_run("Query Hunters  |  Relatório parcial  |  ")
    fonte_run(run, 10)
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
    fonte_run(run_n, 10)
    run_e = cab.add_run()
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run_e._r.append(end)

    capa(doc)

    titulo = paragrafo(doc, "SUMÁRIO", tamanho=12, negrito=True, centro=True, recuo=False, antes=0, depois=12)
    titulo.paragraph_format.page_break_before = True
    bloco = paragrafo(doc, recuo=False, antes=0, depois=0)
    bloco.alignment = WD_ALIGN_PARAGRAPH.LEFT
    sumario(bloco)

    from secoes_relatorio import preencher
    preencher(doc)

    referencias(doc)

    ajustes = doc.settings.element
    atualizar = OxmlElement("w:updateFields")
    atualizar.set(qn("w:val"), "true")
    ajustes.append(atualizar)

    doc.core_properties.title = (
        "Relatório parcial CRISP-DM: previsão de zonas de risco em vias urbanas de Guarulhos"
    )
    doc.core_properties.author = "Query Hunters"
    doc.core_properties.subject = "Data Project: Modeling & Implementation"
    doc.core_properties.language = "pt-BR"
    doc.core_properties.category = "Relatório parcial"

    doc.save(SAIDA)
    print(SAIDA)


if __name__ == "__main__":
    montar()
