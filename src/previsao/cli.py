"""CLI do ARA 902: demo, simular, grafico, serve."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core import AVISO, PREMISSAS_DEMO, grafico_svg, simular
from .server import PORTA_PADRAO, servir


def _fmt(valor: float) -> str:
    return f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def imprimir_resultado(r: dict) -> None:
    p, resumo = r["premissas"], r["resumo"]
    print("ARA 902 — Previsão & Cenários (barômetro de latão)")
    print(AVISO)
    print()
    print(
        f"premissas: receita_base={_fmt(p['receita_base'])} "
        f"crescimento={p['crescimento_medio_pct']:.1f}%±{p['crescimento_desvio_pct']:.1f}% "
        f"custo={_fmt(p['custo_medio'])}±{_fmt(p['custo_desvio'])} "
        f"choque={p['choque_prob_pct']:.0f}%×-{p['choque_magnitude_pct']:.0f}% "
        f"seed={p['seed']} n={p['n']}"
    )
    print(f"media: {_fmt(resumo['media'])}")
    print(f"p10_pessimista: {_fmt(resumo['p10'])}")
    print(f"p50_base_mediana: {_fmt(resumo['mediana_p50'])}")
    print(f"p90_otimista: {_fmt(resumo['p90'])}")
    print(f"minimo: {_fmt(resumo['minimo'])}")
    print(f"maximo: {_fmt(resumo['maximo'])}")
    print(f"desvio_padrao: {_fmt(resumo['desvio_padrao'])}")
    print(f"prob_positivo_pct: {resumo['prob_positivo_pct']:.1f}")
    print()
    print("sensibilidade da mediana (+10% em cada premissa, mesma seed):")
    for s in r["sensibilidade"]:
        sinal = "+" if s["delta_mediana"] >= 0 else ""
        print(f"  {s['premissa']}: delta {sinal}{_fmt(s['delta_mediana'])} "
              f"(nova mediana {_fmt(s['mediana_nova'])})")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="ara902",
        description=(
            "ARA 902 — Previsão & Cenários (barômetro de latão). "
            "Monte Carlo com seed fixa sobre as suas premissas. "
            "Modelo de brinquedo rotulado: não é previsão real, sem rede."
        ),
    )
    parser.add_argument("--version", action="version", version=f"ara902 {__version__}")
    sub = parser.add_subparsers(dest="comando")

    sub.add_parser("demo", help="cenário fictício da demo (seed 902, n=10000)")

    p_sim = sub.add_parser("simular", help="simula com premissas de um arquivo JSON e/ou flags")
    p_sim.add_argument("arquivo", nargs="?", help="JSON de premissas (veja exemplo/cenario.json)")
    for campo in (
        "receita-base", "crescimento-medio-pct", "crescimento-desvio-pct",
        "custo-medio", "custo-desvio", "choque-prob-pct", "choque-magnitude-pct",
    ):
        p_sim.add_argument(f"--{campo}", type=float, default=None)
    p_sim.add_argument("--seed", type=int, default=None)
    p_sim.add_argument("--n", type=int, default=None)

    p_graf = sub.add_parser("grafico", help="histograma SVG da demo")
    p_graf.add_argument("arquivo", nargs="?", help="arquivo de saída (padrão: stdout)")

    p_serve = sub.add_parser("serve", help=f"barômetro web em 127.0.0.1:{PORTA_PADRAO}")
    p_serve.add_argument("--porta", type=int, default=PORTA_PADRAO)

    args = parser.parse_args(argv)
    try:
        if args.comando in (None, "demo"):
            if args.comando is None:
                parser.print_help()
                return 0
            imprimir_resultado(simular(PREMISSAS_DEMO))
        elif args.comando == "simular":
            premissas: dict = {}
            if args.arquivo:
                with open(args.arquivo, encoding="utf-8") as f:
                    premissas = json.load(f)
                if not isinstance(premissas, dict):
                    raise ValueError("arquivo precisa conter um objeto JSON de premissas")
            for campo in (
                "receita_base", "crescimento_medio_pct", "crescimento_desvio_pct",
                "custo_medio", "custo_desvio", "choque_prob_pct",
                "choque_magnitude_pct", "seed", "n",
            ):
                valor = getattr(args, campo)
                if valor is not None:
                    premissas[campo] = valor
            imprimir_resultado(simular(premissas))
        elif args.comando == "grafico":
            svg = grafico_svg()
            if args.arquivo:
                with open(args.arquivo, "w", encoding="utf-8") as f:
                    f.write(svg)
            else:
                sys.stdout.write(svg)
        elif args.comando == "serve":
            servir(args.porta)
    except (ValueError, OSError, json.JSONDecodeError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
