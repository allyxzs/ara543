import json
import sys
import threading
import unittest
import urllib.request
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from eventos.cli import main
from eventos.core import (Convidado, Evento, Fornecedor, demo_evento, distribuir_mesas,
                          grafico_svg, ler_convidados_csv, resumo)
from eventos.server import criar_servidor


class TestResumoDemo(unittest.TestCase):
    def setUp(self):
        self.r = resumo(demo_evento(), date(2026, 12, 15))

    def test_presenca(self):
        self.assertEqual(self.r["convites"], 18)
        self.assertEqual(self.r["confirmados"], 12)
        self.assertEqual(self.r["pessoas_confirmadas"], 19)
        self.assertEqual(self.r["pendentes"], 4)
        self.assertEqual(self.r["pessoas_pendentes"], 6)
        self.assertEqual(self.r["recusados"], 2)
        self.assertEqual(self.r["taxa_resposta_pct"], 77.8)

    def test_mesas_e_orcamento(self):
        self.assertEqual(self.r["mesas_necessarias"], 3)
        self.assertEqual(self.r["mesas_se_todos_confirmarem"], 4)
        self.assertEqual(self.r["custo_total"], 8650.0)
        self.assertEqual(self.r["pago"], 3900.0)
        self.assertEqual(self.r["restante"], 4750.0)
        self.assertEqual(self.r["saldo_orcamento"], -650.0)
        self.assertEqual(self.r["custo_por_pessoa"], 455.26)

    def test_alertas(self):
        texto = " | ".join(self.r["alertas"])
        self.assertIn("orçamento estourado", texto)
        self.assertIn("sem contrato: DJ Rafa Som", texto)
        self.assertIn("sem resposta", texto)
        self.assertEqual(self.r["dias_para_o_evento"], 5)
        self.assertEqual(self.r["tarefas_feitas"], 5)


class TestRegras(unittest.TestCase):
    def test_status_invalido(self):
        with self.assertRaises(ValueError):
            Convidado("X", "talvez")

    def test_pago_maior_que_custo(self):
        with self.assertRaises(ValueError):
            Fornecedor("X", "y", 100, 150)

    def test_csv(self):
        conv = ler_convidados_csv("nome,status,acompanhantes\nAna,confirmado,1\nBeto,pendente,0\n")
        self.assertEqual([c.pessoas for c in conv], [2, 1])
        with self.assertRaises(ValueError):
            ler_convidados_csv("nome,status,acompanhantes\nAna,quem-sabe,0\n")

    def test_mesas_mantem_grupo_junto(self):
        ev = Evento("T", "2026-12-20", convidados=[
            Convidado("A", "confirmado", 6), Convidado("B", "confirmado", 6),
            Convidado("C", "confirmado", 0), Convidado("D", "pendente", 0)])
        mesas = distribuir_mesas(ev)
        self.assertEqual(mesas["Mesa 1"]["pessoas"], 8)   # A(7)+C(1)
        self.assertEqual(mesas["Mesa 2"]["pessoas"], 7)   # B(7)
        self.assertNotIn("D", str(mesas))

    def test_evento_vazio(self):
        r = resumo(Evento("Vazio", "2026-12-20"))
        self.assertEqual(r["mesas_necessarias"], 0)
        self.assertIsNone(r["custo_por_pessoa"])

    def test_grafico_deterministico(self):
        self.assertEqual(grafico_svg(), grafico_svg())
        self.assertIn("19", grafico_svg())


class TestCliEServidor(unittest.TestCase):
    def test_demo_cli(self):
        self.assertEqual(main(["demo"]), 0)

    def test_servidor(self):
        servidor = criar_servidor(0)
        porta = servidor.server_address[1]
        fio = threading.Thread(target=servidor.serve_forever, daemon=True)
        fio.start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{porta}/api/health") as resp:
                self.assertTrue(json.load(resp)["ok"])
            with urllib.request.urlopen(f"http://127.0.0.1:{porta}/api/demo") as resp:
                dados = json.load(resp)
            self.assertEqual(dados["resumo"]["pessoas_confirmadas"], 19)
            with urllib.request.urlopen(f"http://127.0.0.1:{porta}/") as resp:
                self.assertIn("Lista de presença", resp.read().decode("utf-8"))
            pedido = urllib.request.Request(
                f"http://127.0.0.1:{porta}/api/analisar",
                data=json.dumps(dados["evento"]).encode(),
                headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(pedido) as resp:
                self.assertEqual(json.load(resp)["resumo"]["custo_total"], 8650.0)
        finally:
            servidor.shutdown()


if __name__ == "__main__":
    unittest.main()
