<p align="center">
  <img src="assets/demo.gif" width="820" alt="Barômetro de latão: a agulha oscila e assenta na mediana, ao lado das cartas pessimista, base e otimista">
</p>

<p align="center">
  <img src="assets/logo.svg" width="96" alt="Barômetro de latão com agulha apontando para bom tempo">
</p>

<h1 align="center">ARA 902 — Previsão &amp; Cenários</h1>

<p align="center"><em>Futuros prováveis, sinais fracos e apostas — com a agulha à mostra.</em></p>

<p align="center">
  <img src="assets/print.png" width="820" alt="Barômetro de latão ao lado das cartas de cenário pessimista, base e otimista com os valores da demo">
</p>

O **Previsão & Cenários** transforma premissas em distribuição: você
informa receita base, crescimento médio e seu desvio, custo médio e seu
desvio, e um choque ocasional (probabilidade × magnitude); ele roda
**Monte Carlo com seed fixa** (10.000 rodadas na demo) e devolve os
**cenários pessimista (p10), base (mediana) e otimista (p90)**, o
histograma dos resultados, a probabilidade de resultado positivo *nas
suas premissas* e a **sensibilidade** da mediana a cada premissa.
Tudo **100% na sua máquina**, em Python só com a biblioteca padrão.

> **Honestidade científica:** é um **modelo de brinquedo rotulado**.
> Não é previsão real de nada: não usa dados ao vivo, não acessa a rede
> e não sabe nada sobre o seu negócio além das premissas que você
> digitar. O valor dele é pensar "e se?" com números reproduzíveis —
> mesma seed, mesmo resultado — e enxergar onde a aposta é mais frágil.

É o agente **902** da família ARA (9xx — Inteligência & Pesquisa).

## A demonstração

`./bin/ara902 demo` usa premissas fictícias (receita base 100.000,
crescimento 8% ± 12%, custo 82.000 ± 6.000, choque de 10% de chance de
−25% na receita, seed 902, n = 10.000), sempre com os mesmos valores:

| Medida | Valor |
|---|---|
| Média | 23.269,73 |
| **Pessimista (p10)** | **2.499,05** |
| **Base — mediana (p50)** | **24.052,41** |
| **Otimista (p90)** | **42.506,12** |
| Mínimo / máximo | −33.842,43 / 94.169,17 |
| Desvio-padrão | 15.600,91 |
| Prob. de resultado positivo (nas premissas) | 92,3% |

Sensibilidade da mediana (+10% em cada premissa, mesma seed) — onde a
aposta é mais frágil:

| Premissa +10% | Δ mediana |
|---|---|
| receita_base | +10.698,24 |
| custo_medio | −8.200,00 |
| crescimento_medio_pct | +799,78 |
| choque_prob_pct | −217,82 |

<p align="center">
  <img src="assets/grafico.svg" width="820" alt="Histograma dos 10.000 resultados simulados, com faixas até zero em vermelho">
</p>

## Como o brinquedo calcula

Cada rodada sorteia, com `random.Random(seed)`:

1. crescimento ~ Normal(média, desvio) → receita = base × (1 + crescimento);
2. com a probabilidade do choque, receita × (1 − magnitude);
3. custo ~ Normal(média, desvio) → resultado = receita − custo.

Percentis por interpolação linear; cenários são p10/p50/p90 da
distribuição; a sensibilidade repete a simulação com a mesma seed
variando uma premissa por vez em +10%. Sem desvio e sem choque, o
resultado é exato (há teste disso) — a incerteza vem só das premissas.

## Como rodar

Pré-requisito: Python 3.12+ (só a biblioteca padrão, nada para baixar).

```sh
./bin/ara902 demo                          # cenário fictício da demo
./bin/ara902 simular exemplo/cenario.json  # suas premissas (JSON)
./bin/ara902 simular --receita-base 50000 --custo-medio 41000 --seed 7
./bin/ara902 grafico assets/grafico.svg    # histograma SVG da demo
./bin/ara902 serve                         # barômetro web em http://127.0.0.1:9020
./bin/ara902 --help                        # ajuda completa
```

Formato das premissas (veja `exemplo/cenario.json`): `receita_base`,
`crescimento_medio_pct`, `crescimento_desvio_pct`, `custo_medio`,
`custo_desvio`, `choque_prob_pct`, `choque_magnitude_pct`, `seed`, `n`
(100 a 200.000). Também dá para usar o `Makefile`: `make demo`,
`make serve`, `make test`, `make check`.

## O barômetro web

`./bin/ara902 serve` abre o barômetro em **http://127.0.0.1:9020** — só
nesta máquina, nunca na rede. A interface é um **barômetro de latão**
(mostrador com TEMPESTADE…SECO e agulha posicionada pela mediana entre
p10 e p90), as **cartas de cenário** pessimista/base/otimista, o
histograma e a tabela de sensibilidade. Edite as premissas e "gire a
agulha". Tudo desenhado à mão em CSS/SVG, fontes do sistema, zero CDN —
funciona offline.

### API JSON

| Rota | Método | O que faz |
|---|---|---|
| `/` | GET | o barômetro (HTML) |
| `/api/health` | GET | `{"status":"ok", ..., "modelo_de_brinquedo":true}` |
| `/api/demo` | GET | a simulação da demo |
| `/api/simular` | POST | premissas JSON → resumo, cenários, histograma, sensibilidade |

Respostas: `200` sucesso, `400` premissas inválidas, `404` rota
desconhecida. Corpo limitado a 64 KB, `Cache-Control: no-store`.

```sh
curl -s -X POST http://127.0.0.1:9020/api/simular \
  -H 'Content-Type: application/json' \
  -d @exemplo/cenario.json
```

## Testes

```sh
make test    # python3 -m unittest discover -s tests -v
make check   # testes + grafico byte a byte + demo + cenário de exemplo
```

Os testes cobrem os valores fixos da demo (mediana 24.052,41, p10, p90,
92,3%), determinismo por seed, ordem dos percentis, caso exato sem
incerteza, choque certo, interpolação de percentil, histograma somando
n, sensibilidade ordenada com sinais certos, validação de premissas,
gráfico determinístico e o servidor (health, página rotulada, demo e
simular via API).

## Privacidade

Local e privado por construção: o servidor escuta só em `127.0.0.1`,
não há chamadas de rede, CDN, fonte externa, conta ou telemetria. Suas
premissas não saem da máquina.

## Licença

MIT — veja [LICENSE](LICENSE). Copyright (c) 2026 allyxzs.
