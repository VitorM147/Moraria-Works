"""Painel local. Um segredo efêmero protege as decisões contra requisições de outros sites."""
from contextlib import closing
from html import escape as esc
from http.server import BaseHTTPRequestHandler, HTTPServer
import secrets
from urllib.parse import parse_qs, urlsplit
from engine import STAGES, assets, connect, decide, review_hash


def dashboard(db,token):
    blocks=[]
    for p in db.execute("SELECT * FROM projects ORDER BY id DESC"):
        import json
        name=json.loads(p["brief"])["titulo"]
        i,r=p["id"],p["revision"]
        material=assets(db,i,r)
        files="".join(f'<details><summary>{esc(k)}</summary><pre>{esc(v)}</pre></details>' for k,v in material.items())
        form=""
        if p["state"]=="revisão":
            form=f"""<form method="post" action="/decidir"><input type="hidden" name="token" value="{token}">
            <input type="hidden" name="p" value="{i}"><input type="hidden" name="hash" value="{review_hash(i,r,material)}">
            <label>Decisão <select name="acao"><option>aprovado</option><option>revisar</option><option>rejeitado</option><option>suspenso</option></select></label>
            <label>Justificativa <input required maxlength="500" name="nota"></label><button>Registrar decisão</button></form>"""
        queue=" · ".join(esc(f"{STAGES[j[0]]} — {j[1]}") for j in db.execute(
            "SELECT stage,state FROM jobs WHERE project=? AND rev=? ORDER BY stage",(i,r)))
        blocks.append(f'<article><small>PROJETO {i} / VERSÃO {r}</small><h2>{esc(name)}</h2><p>{queue}</p><strong>{esc(p["state"])}</strong>{files}{form}</article>')
    history="".join(f'<li>{esc(x[0])} UTC · #{x[1]} · {esc(x[2])} · {esc(x[3])}</li>' for x in db.execute(
        "SELECT ts,project,actor,message FROM events ORDER BY id DESC LIMIT 60"))
    return """<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
    <title>Escritório | Moraria Works</title><style>*{box-sizing:border-box}body{font:16px/1.55 system-ui;color:#162942;background:#edf2f5;max-width:900px;margin:auto;padding:32px 18px}h1{font-size:2.5rem;margin:0}article{background:white;border-top:4px solid #13786c;border-radius:8px;padding:24px;margin:20px 0}small,strong{color:#17675f}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f4f6f7;padding:14px}summary{cursor:pointer;padding:5px}form{display:flex;gap:10px;flex-wrap:wrap;align-items:end;margin-top:20px}input,button,select{font:inherit;padding:7px}button{color:#fff;background:#16473f;border:0;border-radius:4px}li{margin-bottom:8px}</style><main><h1>Escritório operacional</h1>""" + ("".join(blocks) or "<p>Nenhum experimento aberto.</p>") + "<h2>Histórico de execução</h2><ol>"+history+"</ol></main></html>"


def serve(path,port):
    token=secrets.token_urlsafe(32)
    class Handler(BaseHTTPRequestHandler):
        def reply(self,status,body):
            data=body.encode()
            self.send_response(status)
            self.send_header("Content-Type","text/html; charset=utf-8")
            self.send_header("Cache-Control","no-store")
            self.send_header("Content-Security-Policy","default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'")
            self.send_header("Content-Length",str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def allowed(self):
            return self.headers.get("Host") in (f"127.0.0.1:{port}",f"localhost:{port}")

        def do_GET(self):
            if not self.allowed() or urlsplit(self.path).path!="/":
                return self.reply(404,"Página indisponível")
            with closing(connect(path)) as db:
                self.reply(200,dashboard(db,token))

        def do_POST(self):
            if not self.allowed() or self.path!="/decidir":
                return self.reply(403,"Origem inválida")
            try:
                size=int(self.headers["Content-Length"])
                if not 0<size<8192:
                    raise ValueError("Formulário inválido")
                fields=parse_qs(self.rfile.read(size).decode())
                if not secrets.compare_digest(fields["token"][0],token):
                    return self.reply(403,"Sessão inválida")
                with closing(connect(path)) as db:
                    decide(db,int(fields["p"][0]),fields["hash"][0],fields["acao"][0],fields["nota"][0])
            except (KeyError,TypeError,ValueError) as e:
                return self.reply(400,esc(str(e)))
            self.send_response(303)
            self.send_header("Location","/")
            self.end_headers()
    with HTTPServer(("127.0.0.1",port),Handler) as server:
        print(f"http://127.0.0.1:{port}",flush=True)
        server.serve_forever()
