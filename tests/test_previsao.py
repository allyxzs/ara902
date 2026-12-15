import json
import os
import sys
import threading
import unittest
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from previsao.core import grafico_svg, histograma, percentil, simular, validar
from previsao.server import criar_servidor


class TestNucleo(unittest.TestCase):
    def test_demo_valores_fixos(self):
        r = simular()
        self.assertEqual(r["resumo"]["mediana_p50"], 24052.41)
        self.assertEqual(r["resumo"]["p10"], 2499.05)
        self.assertEqual(r["resumo"]["p90"], 42506.12)
        self.assertEqual(r["resumo"]["prob_positivo_pct"], 92.3)
        self.assertEqual(r["cenarios"]["base_p50"], r["resumo"]["mediana_p50"])

    def test_deterministico_mesma_seed(self):
        a, b = simular(), simular()
        self.assertEqual(a["resumo"], b["resumo"])
        self.assertEqual(a["histograma"], b["histograma"])

    def test_seed_diferente_muda_resultado(self):
        self.assertNotEqual(
            simular({"seed": 1})["resumo"]["mediana_p50"],
            simular({"seed": 2})["resumo"]["mediana_p50"],
        )

    def test_ordem_dos_percentis(self):
        r = simular()["resumo"]
        self.assertLessEqual(r["minimo"], r["p10"])
        self.assertLessEqual(r["p10"], r["mediana_p50"])
        self.assertLessEqual(r["mediana_p50"], r["p90"])
        self.assertLessEqual(r["p90"], r["maximo"])

    def test_sem_incerteza_resultado_exato(self):
        # Sem desvio e sem choque: 100000*1.10 - 80000 = 30000 sempre.
        r = simular({
            "receita_base": 100000, "crescimento_medio_pct": 10,
            "crescimento_desvio_pct": 0, "custo_medio": 80000,
            "custo_desvio": 0, "choque_prob_pct": 0, "n": 500,
        })
        self.assertEqual(r["resumo"]["mediana_p50"], 30000.0)
        self.assertEqual(r["resumo"]["prob_positivo_pct"], 100.0)
        self.assertEqual(r["resumo"]["desvio_padrao"], 0.0)

    def test_choque_certo_reduz_receita(self):
        r = simular({
            "receita_base": 100000, "crescimento_medio_pct": 0,
            "crescimento_desvio_pct": 0, "custo_medio": 0, "custo_desvio": 0,
            "choque_prob_pct": 100, "choque_magnitude_pct": 25, "n": 200,
        })
        self.assertEqual(r["resumo"]["mediana_p50"], 75000.0)

    def test_percentil_interpolacao(self):
        self.assertEqual(percentil([0.0, 10.0], 50), 5.0)
        self.assertEqual(percentil([1.0, 2.0, 3.0, 4.0], 0), 1.0)
        self.assertEqual(percentil([1.0, 2.0, 3.0, 4.0], 100), 4.0)

    def test_histograma_soma_n(self):
        r = simular()
        self.assertEqual(sum(f["contagem"] for f in r["histograma"]), r["premissas"]["n"])
        self.assertEqual(len(histograma([1.0, 2.0, 3.0], faixas=3)), 3)

    def test_sensibilidade_ordenada_e_sinais(self):
        s = simular()["sensibilidade"]
        deltas = [abs(x["delta_mediana"]) for x in s]
        self.assertEqual(deltas, sorted(deltas, reverse=True))
        por_premissa = {x["premissa"]: x["delta_mediana"] for x in s}
        self.assertGreater(por_premissa["receita_base"], 0)
        self.assertLess(por_premissa["custo_medio"], 0)

    def test_validacao(self):
        with self.assertRaises(ValueError):
            validar({"receita_base": -1})
        with self.assertRaises(ValueError):
            validar({"choque_prob_pct": 101})
        with self.assertRaises(ValueError):
            validar({"n": 10})
        with self.assertRaises(ValueError):
            validar({"custo_desvio": -5})

    def test_grafico_deterministico(self):
        a, b = grafico_svg(), grafico_svg()
        self.assertEqual(a, b)
        self.assertIn("<svg", a)
        self.assertIn("modelo de brinquedo", a)


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = criar_servidor(0)
        cls.porta = cls.servidor.server_address[1]
        cls.thread = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()
        cls.servidor.server_close()

    def _get(self, rota):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.porta}{rota}") as r:
            return r.status, r.read().decode("utf-8")

    def test_health(self):
        status, corpo = self._get("/api/health")
        self.assertEqual(status, 200)
        dados = json.loads(corpo)
        self.assertEqual(dados["status"], "ok")
        self.assertEqual(dados["agente"], "ara902")
        self.assertTrue(dados["modelo_de_brinquedo"])

    def test_pagina_barometro_rotulada(self):
        status, html = self._get("/")
        self.assertEqual(status, 200)
        self.assertIn("Barômetro", html)
        self.assertIn("Modelo de brinquedo", html)

    def test_demo_e_simular(self):
        status, corpo = self._get("/api/demo")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(corpo)["resumo"]["mediana_p50"], 24052.41)

        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/simular",
            data=json.dumps({"seed": 7, "n": 1000}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req) as r:
            dados = json.loads(r.read().decode("utf-8"))
        self.assertEqual(dados["premissas"]["seed"], 7)
        self.assertIn("não é previsão real", dados["aviso"])


if __name__ == "__main__":
    unittest.main()
