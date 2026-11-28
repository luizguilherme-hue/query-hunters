"""Ficha de escuta em uma folha A4. Uma ficha por pessoa."""

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BASE = Path(r"D:\CRISP-DM")
SAIDA = BASE / "Formulario_escuta_logradouros.docx"
FONTE = "Calibri"
PRETO = RGBColor(0, 0, 0)


def fonte_run(run, tamanho=10, negrito=False):
    run.font.name = FONTE
    run.font.size = Pt(tamanho)
    run.bold = negrito
    run.font.color.rgb = PRETO
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for atributo in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(atributo), FONTE)


def linha(doc, texto, tamanho=10, negrito=False, antes=1, depois=1, centro=False):
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER if centro else WD_ALIGN_PARAGRAPH.LEFT
    pf = par.paragraph_format
    pf.space_before = Pt(antes)
    pf.space_after = Pt(depois)
    pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
    run = par.add_run(texto)
    fonte_run(run, tamanho, negrito)
    return par


def montar():
    doc = Document()
    secao = doc.sections[0]
    secao.page_width = Cm(21.0)
    secao.page_height = Cm(29.7)
    secao.left_margin = Cm(1.3)
    secao.right_margin = Cm(1.3)
    secao.top_margin = Cm(1.0)
    secao.bottom_margin = Cm(1.0)

    linha(doc, "Query Hunters  ·  escuta de uma pessoa  ·  Guarulhos", 14, True, 0, 2, True)
    linha(
        doc,
        "Ler: “Somos alunos da Faculdade Impacta. São cinco perguntas, cerca de dois minutos, "
        "sem nome. Você pode parar quando quiser. Posso perguntar?”",
        10,
        False,
        0,
        3,
    )
    linha(doc, "Logradouro: ________________________________    Ponto / cruzamento: ______________________________", 11, False, 2, 1)
    linha(doc, "Data: ___/11/2026     Hora: ______     Quem aplicou: ______________________________", 11, False, 1, 2)
    linha(doc, "Adulto (18 anos ou mais):   ☐ sim    ☐ não, encerrar          Quem responde:   ☐ pedestre    ☐ motorista", 11, False, 1, 1)
    linha(doc, "☐ Aceitou     ☐ Recusou (guardar a ficha mesmo assim)", 11, True, 1, 4)

    perguntas = [
        (
            "1. Com que frequência passa neste trecho?",
            "☐ Todo dia    ☐ Algumas vezes por semana    ☐ Algumas vezes por mês    ☐ Raramente ou primeira vez",
        ),
        (
            "2. O trecho parece seguro para quem anda ou dirige aqui?",
            "☐ Sim    ☐ Mais ou menos    ☐ Não    ☐ Não sei dizer",
        ),
        (
            "3. Já viu ou sofreu um sinistro neste trecho?",
            "☐ Não    ☐ Já vi    ☐ Já sofri    ☐ Já vi e já sofri",
        ),
        (
            "4. Principal problema deste trecho (uma opção):",
            "☐ Velocidade    ☐ Motos    ☐ Falta de faixa ou travessia    ☐ Falta de sinal, luz ou visibilidade",
        ),
        (
            "5. O que ajudaria mais (uma opção):",
            "☐ Reduzir velocidade ou fiscalizar    ☐ Faixa ou semáforo    ☐ Iluminação    ☐ Espaço separado para moto ou bicicleta    ☐ Não sei",
        ),
    ]
    for titulo, opcoes in perguntas:
        linha(doc, titulo, 11, True, 5, 0)
        linha(doc, opcoes, 10, False, 0, 0)
    linha(doc, "Outro problema: ________________________________    Outra ajuda: ________________________________", 10, False, 3, 2)
    linha(doc, "Foto do trecho, sem rosto e sem placa:   ☐ sim    ☐ não          Vídeo de 20 a 30 s, da calçada:   ☐ sim    ☐ não", 11, False, 4, 1)
    linha(doc, "O que se vê no lugar (faixa, posto, obra, fila, buraco): ________________________________________________", 10, False, 2, 0)
    linha(
        doc,
        "Na Kubitschek e na Dutra, ficar na calçada, no posto ou na via lateral. Não entrar no leito. Não anotar nome.",
        9,
        False,
        6,
        0,
    )

    doc.save(SAIDA)
    return SAIDA


if __name__ == "__main__":
    print(montar())
