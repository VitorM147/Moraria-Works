"""Extensões declarativas versionadas. Cada projeto recebe uma cópia fixa do manifesto."""
import argparse
import json
import re
from string import Formatter
from contextlib import closing
from pathlib import Path
from engine import connect

def setup(db):
    db.execute("""CREATE TABLE IF NOT EXISTS plugins(id TEXT,version TEXT,body TEXT,active INTEGER,
        PRIMARY KEY(id,version))""")

def check(data):
    for key in ("responsavel","limites","instalacao","remocao","seguranca","modelo"):
        if not isinstance(data.get(key),str) or not data[key].strip():
            raise ValueError("Campo obrigatório: "+key)
    if not re.fullmatch(r"[a-z][a-z0-9-]{0,39}",data["id"]) or not re.fullmatch(r"\d+\.\d+\.\d+",data["versao"]):
        raise ValueError("Identidade ou versão inválida")
    if (data["dependencias"]!=[] or data["permissoes"]!=["ler_brief","escrever_texto_interno"]
        or data["custo_brl"]!=0 or data["eventos"]!=["construir"] or data["ferramentas"]!=["modelo_de_proposta"]):
        raise ValueError("Manifesto excede capacidades autorizadas")
    for _,key,fmt,conv in Formatter().parse(data["modelo"]):
        if key is not None and (key not in ("titulo","comprador","hipotese","teste","preco_proposto_brl") or fmt or conv):
            raise ValueError("Campo de template não permitido")
    return data

def install(db,data):
    check(data)
    body=json.dumps(data,sort_keys=True)
    with db:
        db.execute("BEGIN IMMEDIATE")
        old=db.execute("SELECT body FROM plugins WHERE id=? AND version=?",(data["id"],data["versao"])).fetchone()
        if old and old[0]!=body:
            raise ValueError("Mudança de conteúdo exige nova versão")
        db.execute("UPDATE plugins SET active=0 WHERE id=?",(data["id"],))
        db.execute("INSERT OR REPLACE INTO plugins VALUES(?,?,?,1)",(data["id"],data["versao"],body))

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db",default="company.sqlite")
    p.add_argument("command",choices=["install","disable","list"])
    p.add_argument("value",nargs="?")
    a=p.parse_args()
    with closing(connect(a.db)) as db:
        setup(db)
        if a.command=="install":
            install(db,json.loads(Path(a.value).read_text(encoding="utf-8")))
        elif a.command=="disable":
            with db:
                db.execute("UPDATE plugins SET active=0 WHERE id=?",(a.value,))
        else:
            for row in db.execute("SELECT id,version,active FROM plugins"):
                print(*row)
