"""PDF do roteiro de campo, com cada parada abrindo no Waze."""

from pathlib import Path
from urllib.parse import quote

from fpdf import FPDF

SAIDA = Path(r"D:\CRISP-DM") / "Roteiro_visitas_Guarulhos.pdf"
ARIAL = r"C:\Windows\Fonts\arial.ttf"
ARIAL_NEGRITO = r"C:\Windows\Fonts\arialbd.ttf"

PARADAS = [
    (
        "1",
        "Prioridade 1",
        "Estrada Presidente Juscelino Kubitschek de Oliveira",
        "Estrada Presidente Juscelino Kubitschek de Oliveira, 4243, Jardim Albertina, Guarulhos",
        "A agência dos Correios desse número fecha no sábado. A parada é a calçada em frente. Não entre no leito.",
    ),
    (
        "2",
        "Prioridade 3",
        "Presidente Dutra",
        "Avenida Papa João Paulo I, 2339, Jardim Presidente Dutra, Guarulhos",
        "Posto Ipiranga. Estacione no posto. Fichas da Dutra: motorista parado no pátio e foto da alça. Se o Waze mandar seguir pela pista, pare no posto.",
    ),
    (
        "3",
        "Prioridade 2",
        "Avenida Papa João Paulo I",
        "Avenida Papa João Paulo I, 2611, Guarulhos",
        "Outro ponto da mesma avenida. As fichas desta parada são da Papa João Paulo I, na calçada.",
    ),
    (
        "4",
        "Prioridade 4",
        "Avenida Monteiro Lobato",
        "Terminal Metropolitano Cecap, Avenida Monteiro Lobato com Avenida Tancredo Neves, Parque Cecap, Guarulhos",
        "Fichas da Monteiro Lobato, na calçada do terminal.",
    ),
    (
        "5",
        "Prioridade 5",
        "Avenida Doutor Timóteo Penteado",
        "Avenida Doutor Timóteo Penteado, 2312, Guarulhos",
        "Trecho de comércio. Fique na calçada.",
    ),
    (
        "6",
        "Prioridade 10",
        "Avenida Guarulhos",
        "Avenida Guarulhos com Avenida Tiradentes, Centro, Guarulhos",
        "Está no caminho entre a Timóteo e a Tiradentes. Quinze minutos.",
    ),
    (
        "7",
        "Prioridade 8",
        "Avenida Tiradentes",
        "Avenida Tiradentes com Avenida Paulo Faccini, Guarulhos",
        "Cruzamento do Hospital São Luiz. Estacione numa via lateral e entreviste na calçada.",
    ),
    (
        "8",
        "Prioridade 9",
        "Avenida Otávio Braga de Mesquita",
        "Avenida Otávio Braga de Mesquita, 1450, Vila Barros, Guarulhos",
        "Supermercado Sonda. A entrevista é na calçada da avenida.",
    ),
    (
        "9",
        "Prioridade 6",
        "Rua Jamil João Zarif",
        "Rua Jamil João Zarif, 300, Taboão, Guarulhos",
        "Se o Waze não achar o número 300, busque Jamil João Zarif, Taboão.",
    ),
    (
        "10",
        "Prioridade 7",
        "Avenida Brigadeiro Faria Lima",
        "Avenida Brigadeiro Faria Lima, 401, Jardim Cocaia, Guarulhos",
        "Última parada. Só vá se as seis primeiras já estiverem feitas.",
    ),
]


def waze(endereco: str) -> str:
    return "https://waze.com/ul?q=" + quote(endereco) + "&navigate=yes"


class Roteiro(FPDF):
    def footer(self):
        self.set_y(-12)
        self.set_font("Arial", "", 8)
        self.set_text_color(80, 80, 80)
        self.cell(0, 6, "Query Hunters  ·  toque no endereço para abrir o Waze  ·  " + str(self.page_no()), align="C")


def texto(pdf, conteudo, tamanho=11, negrito=False, antes=1, depois=2):
    pdf.ln(antes)
    pdf.set_font("Arial", "B" if negrito else "", tamanho)
    pdf.set_text_color(0, 0, 0)
    pdf.multi_cell(0, 5.2, conteudo)
    pdf.ln(depois)


def montar():
    pdf = Roteiro(format="A4")
    pdf.set_auto_page_break(auto=True, margin=16)
    pdf.set_margins(14, 14, 14)
    pdf.add_font("Arial", "", ARIAL)
    pdf.add_font("Arial", "B", ARIAL_NEGRITO)
    pdf.add_page()

    texto(pdf, "Query Hunters — roteiro de campo", 16, True, 0, 1)
    texto(
        pdf,
        "Sábado, 28 de novembro de 2026. Guarulhos, de carro. Em cada parada, estacione, desça e fique na calçada. "
        "Toque no endereço: o Waze abre a navegação até aquele ponto. Ao terminar, toque a próxima.",
        11,
        False,
        1,
        2,
    )

    texto(pdf, "Como abordar", 13, True, 1, 1)
    itens = [
        "Leia: “Olá. Somos alunos da Faculdade Impacta. Estamos estudando sinistros neste trecho, com dados públicos. São cinco perguntas, cerca de dois minutos. Não anotamos nome. Você pode parar quando quiser. Posso perguntar?”",
        "Fale só com adulto. Se houver dúvida da idade, não entreviste.",
        "Não peça nome nem assinatura. No celular, marque Aceitou ou Recusou.",
        "Em cada parada: um pedestre e um motorista. Se duas pessoas seguidas recusarem, vá para a próxima parada.",
        "Nas quatro primeiras (Kubitschek, Dutra, Papa João Paulo I e Monteiro Lobato), faça mais uma ficha se alguém aceitar na hora.",
        "Se o tempo acabar, corte da prioridade 10 para a 1. As quatro primeiras são a manhã.",
    ]
    for item in itens:
        pdf.set_font("Arial", "", 11)
        pdf.set_text_color(0, 0, 0)
        pdf.multi_cell(0, 5.2, "•  " + item)
        pdf.ln(1)

    texto(pdf, "O que gravar em cada parada", 13, True, 3, 1)
    for item in [
        "Duas fotos, da calçada: uma da travessia ou da faixa, outra da pista.",
        "Um vídeo de 20 a 30 segundos, da calçada, dizendo o nome da via no começo.",
        "Sem rosto reconhecível e sem placa de veículo.",
        "Na Kubitschek e na Dutra, grave do posto, da calçada ou da via lateral. Não entre no leito.",
    ]:
        pdf.set_font("Arial", "", 11)
        pdf.multi_cell(0, 5.2, "•  " + item)
        pdf.ln(1)

    texto(pdf, "Paradas, na ordem de dirigir", 13, True, 3, 2)

    for numero, prioridade, nome, endereco, nota in PARADAS:
        pdf.set_x(pdf.l_margin)
        pdf.set_font("Arial", "B", 12)
        pdf.set_text_color(0, 0, 0)
        pdf.multi_cell(0, 5.5, f"{numero}.  {nome}   ·   {prioridade}")
        pdf.set_x(pdf.l_margin)
        pdf.set_font("Arial", "", 10)
        pdf.set_text_color(20, 70, 140)
        pdf.multi_cell(0, 5.2, endereco, link=waze(endereco))
        pdf.set_x(pdf.l_margin)
        pdf.set_font("Arial", "", 10)
        pdf.set_text_color(40, 40, 40)
        pdf.multi_cell(0, 5, nota)
        pdf.ln(2.2)

    pdf.output(str(SAIDA))
    return SAIDA


if __name__ == "__main__":
    print(montar())
