import concurrent.futures
import http.client
import json
from pathlib import Path
import re
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from urllib.parse import urlencode
from engine import ROOT


class OperatorFlow(unittest.TestCase):
    def test_dashboard_backup_restore(self):
        with tempfile.TemporaryDirectory() as folder:
            base=Path(folder)
            db=base/"company.sqlite"
            def cmd(*args,path=db):
                return subprocess.check_output([sys.executable,str(ROOT/"operate.py"),"--db",str(path),*map(str,args)],text=True)
            cmd("new")
            cmd("run")
            with socket.socket() as s:
                s.bind(("127.0.0.1",0))
                port=s.getsockname()[1]
            server=subprocess.Popen([sys.executable,str(ROOT/"operate.py"),"--db",str(db),"office","--port",str(port)],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True)
            try:
                self.assertIn(str(port),server.stdout.readline())
                def request(method,path,body=None):
                    conn=http.client.HTTPConnection("127.0.0.1",port,timeout=3)
                    try:
                        conn.request(method,path,body)
                        res=conn.getresponse()
                        return res.status,res.read().decode()
                    finally:
                        conn.close()
                status,html=request("GET","/")
                self.assertEqual(status,200)
                fields={k:re.search(f'name="{k}" value="([^"]+)"',html).group(1) for k in ("token","hash","p")}
                fields.update(acao="aprovado",nota="Teste do proprietário")
                self.assertEqual(request("POST","/decidir",urlencode(dict(fields,token="incorreto")))[0],403)
                self.assertEqual(request("POST","/decidir",urlencode(fields))[0],303)
                self.assertEqual(request("POST","/decidir",urlencode(fields))[0],400)
            finally:
                server.terminate()
                server.wait(5)
                server.stdout.close()
            backup=base/"backup.sqlite"
            recovered=base/"recovered.sqlite"
            cmd("backup",backup)
            cmd("restore",backup,path=recovered)
            self.assertIn("aprovado",cmd("list",path=recovered))
            self.assertEqual(cmd("list"),cmd("list",path=recovered))
            dest=base/"out"
            cmd("export","1",dest,path=recovered)
            self.assertEqual(len(json.loads((dest/"demonstracao.json").read_text())),4)
