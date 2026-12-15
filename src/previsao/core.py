"""Núcleo do ARA 902: Monte Carlo determinístico (seed fixa), percentis,
cenários otimista/base/pessimista, histograma e sensibilidade.

MODELO DE BRINQUEDO: os números saem das premissas que você informa
(receita base, crescimento médio/desvio, custo médio/desvio e um choque
ocasional). Não é previsão real de nada — é uma calculadora de cenários
para pensar "e se?", rotulada como tal na UI, no README e na saída.
"""

from __future__ import annotations

import math
import random
import statistics

AVISO = (
    "Modelo de brinquedo (Monte Carlo com seed fixa sobre as suas premissas): "
    "não é previsão real, não usa dados ao vivo nem rede."
)

PREMISSAS_DEMO = {
    "receita_base": 100000.0,
    "crescimento_medio_pct": 8.0,
    "crescimento_desvio_pct": 12.0,
    "custo_medio": 82000.0,
    "custo_desvio": 6000.0,
    "choque_prob_pct": 10.0,
    "choque_magnitude_pct": 25.0,
    "seed": 902,
    "n": 10000,
}


def validar(premissas: dict) -> dict:
    """Valida e normaliza as premissas; erro claro se algo estiver fora."""
    p = dict(PREMISSAS_DEMO)
    p.update(premissas or {})
    numeros = [
        "receita_base", "crescimento_medio_pct", "crescimento_desvio_pct",
        "custo_medio", "custo_desvio", "choque_prob_pct", "choque_magnitude_pct",
    ]
    for campo in numeros:
        try:
            p[campo] = float(p[campo])
        except (TypeError, ValueError):
            raise ValueError(f"premissa '{campo}' precisa ser número") from None
        if not math.isfinite(p[campo]):
            raise ValueError(f"premissa '{campo}' precisa ser finita")
    if p["receita_base"] <= 0:
        raise ValueError("receita_base precisa ser positiva")
    if p["crescimento_desvio_pct"] < 0 or p["custo_desvio"] < 0:
        raise ValueError("desvios não podem ser negativos")
    if not 0 <= p["choque_prob_pct"] <= 100:
        raise ValueError("choque_prob_pct precisa estar entre 0 e 100")
    if not 0 <= p["choque_magnitude_pct"] <= 100:
        raise ValueError("choque_magnitude_pct precisa estar entre 0 e 100")
    p["seed"] = int(p["seed"])
    p["n"] = int(p["n"])
    if not 100 <= p["n"] <= 200000:
        raise ValueError("n (simulações) precisa estar entre 100 e 200000")
    return p


def _amostrar(p: dict) -> list[float]:
    """Resultado de cada rodada: receita crescida (com choque ocasional)
    menos custo sorteado. Tudo com random.Random(seed) — reproduzível."""
    rng = random.Random(p["seed"])
    resultados = []
    for _ in range(p["n"]):
        crescimento = rng.gauss(p["crescimento_medio_pct"], p["crescimento_desvio_pct"])
        receita = p["receita_base"] * (1 + crescimento / 100.0)
        if rng.random() * 100.0 < p["choque_prob_pct"]:
            receita *= 1 - p["choque_magnitude_pct"] / 100.0
        custo = rng.gauss(p["custo_medio"], p["custo_desvio"])
        resultados.append(receita - custo)
    return resultados


def percentil(valores_ordenados: list[float], q: float) -> float:
    """Percentil por interpolação linear (método clássico)."""
    if not valores_ordenados:
        raise ValueError("sem valores para percentil")
    if len(valores_ordenados) == 1:
        return valores_ordenados[0]
    posicao = q / 100.0 * (len(valores_ordenados) - 1)
    baixo = math.floor(posicao)
    alto = math.ceil(posicao)
    if baixo == alto:
        return valores_ordenados[int(posicao)]
    fracao = posicao - baixo
    return valores_ordenados[baixo] * (1 - fracao) + valores_ordenados[alto] * fracao


def histograma(valores: list[float], faixas: int = 12) -> list[dict]:
    minimo, maximo = min(valores), max(valores)
    if minimo == maximo:
        return [{"inicio": round(minimo, 2), "fim": round(maximo, 2), "contagem": len(valores)}]
    largura = (maximo - minimo) / faixas
    contagens = [0] * faixas
    for v in valores:
        indice = min(faixas - 1, int((v - minimo) / largura))
        contagens[indice] += 1
    return [
        {
            "inicio": round(minimo + i * largura, 2),
            "fim": round(minimo + (i + 1) * largura, 2),
            "contagem": contagens[i],
        }
        for i in range(faixas)
    ]


def _resumo(p: dict, valores: list[float]) -> dict:
    ordenados = sorted(valores)
    return {
        "media": round(statistics.fmean(valores), 2),
        "mediana_p50": round(percentil(ordenados, 50), 2),
        "p10": round(percentil(ordenados, 10), 2),
        "p90": round(percentil(ordenados, 90), 2),
        "minimo": round(ordenados[0], 2),
        "maximo": round(ordenados[-1], 2),
        "desvio_padrao": round(statistics.pstdev(valores), 2),
        "prob_positivo_pct": round(
            sum(1 for v in valores if v > 0) / len(valores) * 100, 1
        ),
    }


def simular(premissas: dict | None = None) -> dict:
    """Roda o Monte Carlo e monta cenários + sensibilidade.

    Cenários: pessimista = p10, base = p50 (mediana), otimista = p90.
    Sensibilidade: varia cada premissa-chave em +10% (mesma seed) e mede
    o deslocamento da mediana — mostra onde a aposta é mais frágil.
    """
    p = validar(premissas or {})
    valores = _amostrar(p)
    resumo = _resumo(p, valores)

    sensibilidade = []
    for campo in ("receita_base", "crescimento_medio_pct", "custo_medio", "choque_prob_pct"):
        alterada = dict(p)
        base = p[campo]
        alterada[campo] = base * 1.10 if base != 0 else 1.0
        mediana_nova = _resumo(alterada, _amostrar(alterada))["mediana_p50"]
        sensibilidade.append(
            {
                "premissa": campo,
                "variacao": "+10%",
                "mediana_nova": mediana_nova,
                "delta_mediana": round(mediana_nova - resumo["mediana_p50"], 2),
            }
        )
    sensibilidade.sort(key=lambda s: abs(s["delta_mediana"]), reverse=True)

    return {
        "premissas": p,
        "resumo": resumo,
        "cenarios": {
            "pessimista_p10": resumo["p10"],
            "base_p50": resumo["mediana_p50"],
            "otimista_p90": resumo["p90"],
        },
        "histograma": histograma(valores),
        "sensibilidade": sensibilidade,
        "aviso": AVISO,
    }


def grafico_svg(resultado: dict | None = None) -> str:
    """Histograma SVG determinístico do resultado (demo por padrão)."""
    r = resultado or simular()
    faixas = r["histograma"]
    largura, altura = 820, 420
    x0, y_base, largura_util, altura_util = 70, 350, 700, 240
    maior = max(f["contagem"] for f in faixas) or 1
    largura_faixa = largura_util / len(faixas)
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}" '
        f'viewBox="0 0 {largura} {altura}">',
        '<rect width="100%" height="100%" fill="#f4ead2"/>',
        '<text x="24" y="38" font-family="Georgia,serif" font-size="21" fill="#4a3418">'
        "ARA 902 · Distribuição dos resultados simulados</text>",
        f'<text x="24" y="60" font-family="monospace" font-size="12" fill="#7a5c2e">'
        f"n={r['premissas']['n']} · seed={r['premissas']['seed']} · "
        f"p10={r['resumo']['p10']:.0f} · p50={r['resumo']['mediana_p50']:.0f} · "
        f"p90={r['resumo']['p90']:.0f} · modelo de brinquedo, não é previsão real</text>",
    ]
    for i, faixa in enumerate(faixas):
        h = faixa["contagem"] / maior * altura_util
        x = x0 + i * largura_faixa
        cor = "#b03a2e" if faixa["fim"] <= 0 else "#2e6f5e"
        partes.append(
            f'<rect x="{x:.1f}" y="{y_base - h:.1f}" width="{largura_faixa - 3:.1f}" '
            f'height="{h:.1f}" fill="{cor}" opacity="0.9"/>'
        )
        partes.append(
            f'<text x="{x + largura_faixa / 2:.1f}" y="{y_base - h - 6:.1f}" '
            f'font-family="monospace" font-size="10" fill="#4a3418" '
            f'text-anchor="middle">{faixa["contagem"]}</text>'
        )
    # linha do zero, se estiver dentro do intervalo
    minimo, maximo = faixas[0]["inicio"], faixas[-1]["fim"]
    if minimo < 0 < maximo:
        x_zero = x0 + (0 - minimo) / (maximo - minimo) * largura_util
        partes.append(
            f'<line x1="{x_zero:.1f}" y1="{y_base - altura_util - 14}" x2="{x_zero:.1f}" '
            f'y2="{y_base}" stroke="#4a3418" stroke-width="2" stroke-dasharray="5 4"/>'
        )
        partes.append(
            f'<text x="{x_zero:.1f}" y="{y_base - altura_util - 20}" font-family="monospace" '
            f'font-size="11" fill="#4a3418" text-anchor="middle">zero</text>'
        )
    partes.append(
        f'<line x1="{x0}" y1="{y_base}" x2="{x0 + largura_util}" y2="{y_base}" '
        'stroke="#4a3418" stroke-width="2"/>'
    )
    partes.append(
        f'<text x="{x0}" y="{y_base + 22}" font-family="monospace" font-size="11" '
        f'fill="#7a5c2e">{minimo:.0f}</text>'
    )
    partes.append(
        f'<text x="{x0 + largura_util}" y="{y_base + 22}" font-family="monospace" '
        f'font-size="11" fill="#7a5c2e" text-anchor="end">{maximo:.0f}</text>'
    )
    partes.append(
        f'<text x="24" y="{altura - 16}" font-family="monospace" font-size="11" '
        f'fill="#7a5c2e">prob. de resultado positivo nas premissas: '
        f"{r['resumo']['prob_positivo_pct']:.1f}% · vermelho = faixas até zero</text>"
    )
    partes.append("</svg>")
    return "\n".join(partes) + "\n"
