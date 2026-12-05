import json
import unittest
from unittest.mock import patch
from engine import ROOT,assets,connect,create,step
from plugins import setup,install
from finance import report,setup as ledger
from radar import ingest
from evaluate import score,CRITERIA

class Extensions(unittest.TestCase):
    def setUp(self):
        self.db=connect(":memory:")
        self.addCleanup(self.db.close)
    def test_plugin_is_pinned(self):
        setup(self.db)
        manifest=json.loads((ROOT/"plugins/service-brief.json").read_text())
        install(self.db,manifest)
        create(self.db,json.loads((ROOT/"examples/servico.json").read_text()))
        manifest["modelo"]="Nova oferta"
        with self.assertRaises(ValueError):
            install(self.db,manifest)
        manifest["versao"]="2.0.0"
        install(self.db,manifest)
        while step(self.db):
            pass
        self.assertIn("Piloto de serviço",assets(self.db,1,1)["proposta.md"])
    def test_radar_idempotent(self):
        data=b"<rss><channel><item><title>A</title><pubDate>Mon</pubDate></item></channel></rss>"
        self.assertEqual(ingest(self.db,data,"BR"),1)
        self.assertEqual(ingest(self.db,data,"BR"),0)
    def test_cash(self):
        ledger(self.db)
        create(self.db,json.loads((ROOT/"examples/experimento.json").read_text()))
        self.db.executemany("INSERT INTO ledger VALUES(?,1,'2026-12-01',?,?)",[("x","recebimento",10000),("y","reembolso",3000),("z","custo_variavel",1000)])
        self.assertEqual(report(self.db,"2026-12")["resultado_de_caixa"],6000)
    def test_scores(self):
        self.assertEqual(score(dict.fromkeys(CRITERIA,7)),7)
        with self.assertRaises(ValueError):
            score(dict.fromkeys(CRITERIA,11))
