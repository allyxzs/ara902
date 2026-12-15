#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif (820x460) a partir da saída
REAL de `./bin/ara902 demo` — percentis parseados na hora.
Cena: barômetro de latão com agulha e cartas de cenário.
Modelo de brinquedo rotulado, como no resto do agente."""
import math
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
L, A = 820, 460
FD = "/usr/share/fonts/truetype/dejavu/"


def fonte(nome, tam):
    return ImageFont.truetype(FD + nome, tam)


SERIF_B = lambda t: fonte("DejaVuSerif-Bold.ttf", t)  # noqa: E731
SERIF_I = lambda t: fonte("DejaVuSerif-Italic.ttf", t)  # noqa: E731
MONO = lambda t: fonte("DejaVuSansMono.ttf", t)  # noqa: E731
MONO_B = lambda t: fonte("DejaVuSansMono-Bold.ttf", t)  # noqa: E731


def numero(texto):
    return float(texto.replace(".", "").replace(",", "."))


def ler_demo():
    saida = subprocess.run([str(RAIZ / "bin" / "ara902"), "demo"],
                           capture_output=True, text=True, check=True, cwd=RAIZ).stdout
    dados = {}
    for chave, rotulo in [("p10", "p10_pessimista"), ("p50", "p50_base_mediana"),
                          ("p90", "p90_otimista"), ("prob", "prob_positivo_pct")]:
        m = re.search(rf"^{rotulo}: ([\d.,]+)", saida, re.M)
        if not m:
            sys.exit(f"demo inesperada: sem {rotulo}")
        dados[chave] = numero(m.group(1))
    return dados


def fmt(v):
    return f"{v:,.0f}".replace(",", ".")


def cena(dados, frac_agulha=1.0):
    img = Image.new("RGB", (L, A), (233, 220, 192))
    d = ImageDraw.Draw(img, "RGBA")
    d.text((32, 20), "ARA 902 · Barômetro de Cenários", font=SERIF_B(25), fill=(74, 52, 24))
    d.text((32, 54), "Previsão & Cenários — modelo de brinquedo, não é previsão real",
           font=SERIF_I(14), fill=(122, 92, 46))
    # barômetro
    cx, cy, r = 205, 262, 148
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(176, 138, 62),
              outline=(94, 69, 31), width=4)
    d.ellipse([cx - r + 16, cy - r + 16, cx + r - 16, cy + r - 16],
              fill=(253, 246, 223), outline=(201, 180, 138), width=2)
    rotulos = ["TEMPESTADE", "CHUVA", "VARIÁVEL", "BOM TEMPO", "SECO"]
    for i, rotulo in enumerate(rotulos):
        ang = math.radians(-110 + i * 55)
        tx, ty = cx + math.sin(ang) * 104, cy - math.cos(ang) * 104
        d.text((tx, ty), rotulo, font=SERIF_B(11), fill=(94, 69, 31), anchor="mm")
        x1, y1 = cx + math.sin(ang) * 84, cy - math.cos(ang) * 84
        x2, y2 = cx + math.sin(ang) * 94, cy - math.cos(ang) * 94
        d.line([(x1, y1), (x2, y2)], fill=(94, 69, 31), width=3)
    frac = (dados["p50"] - dados["p10"]) / (dados["p90"] - dados["p10"])
    ang = math.radians(-110 + frac * frac_agulha * 220)
    d.line([(cx, cy), (cx + math.sin(ang) * 82, cy - math.cos(ang) * 82)],
           fill=(176, 58, 46), width=6)
    d.ellipse([cx - 11, cy - 11, cx + 11, cy + 11], fill=(122, 92, 46),
              outline=(94, 69, 31), width=2)
    d.text((cx, cy + 52), "ARA 902", font=SERIF_B(13), fill=(122, 92, 46), anchor="mm")
    d.text((cx, cy + r + 22), f"mediana {fmt(dados['p50'])}", font=MONO_B(15),
           fill=(74, 52, 24), anchor="mm")
    # cartas de cenário
    cartas = [("PESSIMISTA", "p10", (176, 58, 46), "percentil 10"),
              ("BASE", "p50", (168, 132, 44), "mediana"),
              ("OTIMISTA", "p90", (46, 111, 94), "percentil 90")]
    for i, (nome, chave, cor, sub) in enumerate(cartas):
        x = 410 + i * 132
        y = 118 + (0 if i == 1 else 14)
        d.rounded_rectangle([x + 4, y + 6, x + 124, y + 176], 10, fill=(0, 0, 0, 50))
        d.rounded_rectangle([x, y, x + 120, y + 170], 10, fill=(255, 250, 240),
                            outline=(201, 180, 138), width=2)
        d.rectangle([x, y, x + 120, y + 12], fill=cor)
        d.text((x + 60, y + 44), nome, font=SERIF_B(13), fill=(74, 52, 24), anchor="mm")
        d.text((x + 60, y + 86), fmt(dados[chave]), font=MONO_B(19), fill=cor, anchor="mm")
        d.text((x + 60, y + 118), sub, font=MONO(11), fill=(122, 92, 46), anchor="mm")
    d.text((410, 330), f"prob. positivo nas premissas: {dados['prob']:.1f}%",
           font=MONO(14), fill=(74, 52, 24))
    d.text((410, 358), "Monte Carlo · seed 902 · n=10000", font=MONO(13), fill=(122, 92, 46))
    d.text((32, A - 30), "mesma seed, mesmo resultado · só nesta máquina · 127.0.0.1:9020",
           font=MONO(12.5), fill=(122, 92, 46))
    return img


def main():
    dados = ler_demo()
    cena(dados).save(RAIZ / "assets" / "print.png")
    quadros = []
    for i in range(12):
        # agulha oscila e assenta na mediana
        frac = 1 - math.exp(-i / 3.2) * math.cos(i * 1.15)
        quadros.append(cena(dados, frac))
    quadros[0].save(RAIZ / "assets" / "demo.gif", save_all=True,
                    append_images=quadros[1:], duration=420, loop=0)
    print("assets gerados: print.png e demo.gif (12 quadros)")


if __name__ == "__main__":
    main()
