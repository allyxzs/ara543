#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif (820x460) do ARA 543 com PIL.

Desenha o mesmo objeto da interface: convite de papel creme com borda
dourada, selo de cera e lista de presença. No GIF, os ✓ da lista vão
aparecendo um a um (12 quadros).
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parents[1]
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

CONVIDADOS = [
    ("Ana Beatriz +1", "ok"), ("Carlos Mota +1", "ok"), ("Dona Rita", "ok"),
    ("Felipe Prado +2", "ok"), ("Gabi Nunes", "ok"), ("Heitor Sales +1", "ok"),
    ("Iara Fontoura", "ok"), ("João Pedro +1", "ok"), ("Karina Leal", "ok"),
    ("Lucas Vieira", "ok"), ("Marina Duarte +1", "ok"), ("Otávio Reis", "ok"),
    ("Paula Mendes +1", "pend"), ("Rafael Costa", "pend"),
    ("Sofia Almeida +1", "pend"), ("Tomás Ribeiro", "pend"),
    ("Úrsula Prado", "nao"), ("Vitor Hugo +1", "nao"),
]
CORES = {"ok": (122, 158, 67), "pend": (217, 164, 65), "nao": (181, 84, 74)}
MARCAS = {"ok": "✓", "pend": "?", "nao": "✗"}


def fonte(caminho, tamanho):
    return ImageFont.truetype(caminho, tamanho)


def cena(marcados: int) -> Image.Image:
    img = Image.new("RGB", (820, 460), (61, 74, 58))
    d = ImageDraw.Draw(img)
    for x in range(0, 820, 22):
        for y in range(0, 460, 22):
            d.point((x + 6, y + 6), fill=(74, 90, 70))
    d.rectangle([70, 34, 750, 430], fill=(253, 248, 238), outline=(176, 141, 79), width=3)
    d.rectangle([82, 46, 738, 418], outline=(217, 201, 163), width=1)
    # selo de cera
    d.ellipse([668, 18, 742, 92], fill=(142, 53, 44))
    d.ellipse([680, 30, 730, 80], outline=(246, 227, 200), width=2)
    d.text((705, 55), "543", font=fonte(SERIF_B, 20), fill=(246, 227, 200), anchor="mm")
    d.text((410, 72), "A R A · 5 4 3 · E V E N T O S", font=fonte(SERIF, 13),
           fill=(176, 141, 79), anchor="mm")
    d.text((410, 104), "Aniversário da Lia — 30 anos", font=fonte(SERIF, 29),
           fill=(74, 63, 48), anchor="mm")
    d.text((410, 134), "sábado, 20 de dezembro · Salão Girassol · faltam 5 dias",
           font=fonte(SERIF_I, 15), fill=(138, 122, 95), anchor="mm")
    d.text((410, 162), "19 pessoas confirmadas · 4 sem resposta · 3 mesas de 8 · R$ 4.750,00 a pagar",
           font=fonte(SERIF_B, 15), fill=(122, 92, 34), anchor="mm")
    d.line([120, 182, 700, 182], fill=(217, 201, 163), width=1)
    for i, (nome, status) in enumerate(CONVIDADOS):
        coluna, linha = divmod(i, 9)
        x, y = 130 + coluna * 310, 198 + linha * 24
        if i < marcados:
            d.text((x, y), MARCAS[status], font=fonte(SANS_B, 15), fill=CORES[status])
            cor_nome = (160, 140, 120) if status == "nao" else (74, 63, 48)
            d.text((x + 26, y + 1), nome, font=fonte(SERIF, 15), fill=cor_nome)
            if status == "nao":
                largura = d.textlength(nome, font=fonte(SERIF, 15))
                d.line([x + 26, y + 10, x + 26 + largura, y + 10], fill=CORES["nao"], width=1)
        else:
            d.text((x + 26, y + 1), nome, font=fonte(SERIF, 15), fill=(190, 175, 150))
    return img


def main():
    assets = RAIZ / "assets"
    assets.mkdir(exist_ok=True)
    cena(len(CONVIDADOS)).save(assets / "print.png")
    quadros = [cena(round(len(CONVIDADOS) * i / 11)) for i in range(12)]
    quadros[0].save(assets / "demo.gif", save_all=True, append_images=quadros[1:],
                    duration=420, loop=0)
    print("assets/print.png e assets/demo.gif gerados (820x460, 12 quadros)")


if __name__ == "__main__":
    main()
