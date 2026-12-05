"""Fila de pareceres manuais nas interfaces oficiais. Uma reserva por provedor."""
import argparse
from contextlib import closing
from datetime import datetime,timezone
from pathlib import Path
import time
from engine import ROOT,connect,event

ROLES={"codex":"forge","claude":"iris","grok":"atlas"}
def setup(db):
    db.executescript("""
    CREATE TABLE IF NOT EXISTS requests(id INTEGER PRIMARY KEY,project INTEGER REFERENCES projects,
    rev INTEGER,provider TEXT,question TEXT,state TEXT DEFAULT 'pendente',result TEXT);
    CREATE TABLE IF NOT EXISTS quotas(provider TEXT PRIMARY KEY,resume REAL NOT NULL);
    """)

def act(db,a):
    with db:
        db.execute("BEGIN IMMEDIATE")
        if a.cmd=="list":
            for row in db.execute("SELECT id,project,rev,provider,state FROM requests"):
                print(dict(row))
        elif a.cmd=="add":
            row=db.execute("SELECT revision FROM projects WHERE id=?",(a.project,)).fetchone()
            if not row or not a.question.strip():
                raise ValueError("Projeto ou pergunta inválida")
            i=db.execute("INSERT INTO requests(project,rev,provider,question) VALUES(?,?,?,?)",(a.project,row[0],a.provider,a.question)).lastrowid
            event(db,a.project,row[0],"Presidente",f"Parecer #{i} solicitado a {a.provider}")
            print(i)
        elif a.cmd=="pause":
            resume=datetime.fromisoformat(a.until)
            if resume.tzinfo is None or resume.timestamp()<=time.time():
                raise ValueError("Informe horário futuro com fuso")
            db.execute("INSERT OR REPLACE INTO quotas VALUES(?,?)",(a.provider,resume.timestamp()))
            db.execute("UPDATE requests SET state='pendente' WHERE provider=? AND state='reservado'",(a.provider,))
        elif a.cmd=="next":
            quota=db.execute("SELECT resume FROM quotas WHERE provider=?",(a.provider,)).fetchone()
            if quota and quota[0]>time.time():
                raise ValueError("Provedor pausado até "+datetime.fromtimestamp(quota[0],timezone.utc).isoformat())
            row=db.execute("""SELECT q.*,p.brief FROM requests q JOIN projects p ON p.id=q.project
               WHERE provider=? AND q.rev=p.revision AND q.state IN ('pendente','reservado')
               AND p.state IN ('aberto','revisão') ORDER BY CASE q.state WHEN 'reservado' THEN 0 ELSE 1 END,q.id LIMIT 1""",(a.provider,)).fetchone()
            if row:
                db.execute("UPDATE requests SET state='reservado' WHERE id=?",(row["id"],))
                print("Solicitação",row["id"],"· versão",row["rev"])
                print((ROOT/"agents"/(ROLES[a.provider]+".md")).read_text(encoding="utf-8"))
                print(row["question"],"\nDados para análise:\n",row["brief"])
        elif a.cmd=="finish":
            row=db.execute("""SELECT q.* FROM requests q JOIN projects p ON p.id=q.project
                WHERE q.id=? AND q.state='reservado' AND p.revision=q.rev AND p.state IN ('aberto','revisão')""",(a.id,)).fetchone()
            if not row:
                raise ValueError("Reserva ausente ou desatualizada")
            result=Path(a.file).read_text(encoding="utf-8").strip()
            if not 0<len(result)<=16000:
                raise ValueError("Resposta deve ter de 1 a 16000 caracteres")
            db.execute("UPDATE requests SET state='concluído',result=? WHERE id=?",(result,a.id))
            db.execute("INSERT INTO assets VALUES(?,?,?,?)",(row["project"],row["rev"],f"parecer-{a.id}.md",result))
            event(db,row["project"],row["rev"],row["provider"],f"Parecer #{a.id} importado pelo presidente")

if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--db",default="company.sqlite")
    sub=cli.add_subparsers(dest="cmd",required=True)
    sub.add_parser("list")
    p=sub.add_parser("add")
    p.add_argument("project",type=int)
    p.add_argument("provider",choices=ROLES)
    p.add_argument("question")
    p=sub.add_parser("next")
    p.add_argument("provider",choices=ROLES)
    p=sub.add_parser("pause")
    p.add_argument("provider",choices=ROLES)
    p.add_argument("until")
    p=sub.add_parser("finish")
    p.add_argument("id",type=int)
    p.add_argument("file")
    a=cli.parse_args()
    with closing(connect(a.db)) as db:
        setup(db)
        try:
            act(db,a)
        except (ValueError,OSError) as err:
            raise SystemExit(str(err))
