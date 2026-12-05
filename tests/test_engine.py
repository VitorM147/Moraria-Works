import json
import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from unittest.mock import patch
from engine import ROOT,assets,connect,create,decide,review_hash,revise,step
from inference import run
from office import dashboard
from product.reconcile import load


class Workflow(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/"db.sqlite"
        self.db=connect(self.path)
        self.addCleanup(self.db.close)
        self.brief=json.loads((ROOT/"examples/experimento.json").read_text(encoding="utf-8"))
        self.project=create(self.db,self.brief)

    def test_restart_concurrency_and_revision(self):
        def drain():
            with closing(connect(self.path)) as db:
                while step(db):
                    pass
        with ThreadPoolExecutor(3) as workers:
            list(workers.map(lambda _:drain(),range(3)))
        material=assets(self.db,1,1)
        self.assertEqual(len(material),5)
        self.assertIn("Registrar decisão",dashboard(self.db,"token"))
        with self.assertRaises(ValueError):
            decide(self.db,1,"anterior","aprovado","teste")
        decide(self.db,1,review_hash(1,1,material),"aprovado","teste")
        revise(self.db,1,self.brief)
        self.assertEqual(self.db.execute("SELECT state FROM projects").fetchone()[0],"aberto")
        self.assertEqual(material,assets(self.db,1,1))

    def test_failure_recovery(self):
        with patch("engine.produce",side_effect=ValueError("fixture")):
            step(self.db)
        self.assertFalse(step(self.db))
        self.assertEqual(self.db.execute("SELECT error FROM jobs").fetchone()[0],"fixture")
        with self.db:
            self.db.execute("UPDATE jobs SET state='pendente'")
        self.assertTrue(step(self.db))

    def test_limit(self):
        for _ in range(4):
            create(self.db,self.brief)
        with self.assertRaises(ValueError):
            create(self.db,self.brief)

    def test_duplicate(self):
        file=Path(self.tmp.name)/"bad.csv"
        file.write_text("id,valor\nA,1\nA,2\n")
        with self.assertRaises(ValueError):
            load(file)

    def test_model_handoff(self):
        while step(self.db):
            pass
        with patch("inference.request",side_effect=[{"model_info":{"x":1}},{"done":True,"response":"parecer do Atlas"},{"done":True,"response":"auditoria independente"}]) as client:
            run(self.db,1,"local:test")
            self.assertIn("parecer do Atlas",client.call_args.args[2]["prompt"])
        self.assertIn("parecer-ia.md",assets(self.db,1,1))
