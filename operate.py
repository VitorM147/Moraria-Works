import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3
from engine import ROOT, assets, connect, create, digest, event, revise, step
from office import serve

def main():
    cli=argparse.ArgumentParser(description="Moraria Works • operação local")
    cli.add_argument("--db",default="company.sqlite")
    sub=cli.add_subparsers(dest="cmd",required=True)
    sub.add_parser("init")
    sub.add_parser("run")
    sub.add_parser("list")
    start=sub.add_parser("new")
    start.add_argument("brief",nargs="?",default=str(ROOT/"examples/experimento.json"))
    edit=sub.add_parser("revise")
    edit.add_argument("id",type=int)
    edit.add_argument("brief")
    web=sub.add_parser("office")
    web.add_argument("--port",type=int,default=8765)
    retry=sub.add_parser("retry")
    retry.add_argument("job",type=int)
    for name in ("export","handoff","receive","observe","radar"):
        p=sub.add_parser(name)
        p.add_argument("id",type=int)
        p.add_argument("value",help="Nova pasta, provedor, arquivo de texto, observação ou CSV do Trends")
    for name in ("backup","restore"):
        sub.add_parser(name).add_argument("file")
    a=cli.parse_args()
    if a.cmd in ("backup","restore"):
        source,target=(a.db,a.file) if a.cmd=="backup" else (a.file,a.db)
        with closing(sqlite3.connect(Path(source).resolve().as_uri()+"?mode=ro",uri=True)) as orig:
            if orig.execute("pragma integrity_check").fetchone()[0]!="ok":
                raise ValueError("Origem inválida")
            if not orig.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='projects'").fetchone():
                raise ValueError("Base operacional ausente")
            with Path(target).open("xb"):
                pass
            try:
                with closing(sqlite3.connect(target)) as dst:
                    orig.backup(dst)
            except BaseException:
                Path(target).unlink()
                raise
        return
    if a.cmd=="office":
        return serve(a.db,a.port)
    with closing(connect(a.db)) as db:
        if a.cmd=="init":
            print("Banco pronto.")
        elif a.cmd=="new":
            print(create(db,json.loads(Path(a.brief).read_text(encoding="utf-8"))))
        elif a.cmd=="revise":
            revise(db,a.id,json.loads(Path(a.brief).read_text(encoding="utf-8")))
        elif a.cmd=="run":
            count=0
            while count<30 and step(db):
                count+=1
            print(f"{count} etapas processadas")
            if db.execute("SELECT 1 FROM jobs WHERE state='falha' LIMIT 1").fetchone():
                raise SystemExit("Há falhas. Consulte list.")
        elif a.cmd=="list":
            for row in db.execute("SELECT p.id,p.state,p.revision,j.id job,j.stage,j.state etapa,j.error FROM projects p JOIN jobs j ON j.project=p.id AND j.rev=p.revision ORDER BY p.id,j.id"):
                print(dict(row))
        elif a.cmd=="retry":
            with db:
                row=db.execute("UPDATE jobs SET state='pendente' WHERE id=? AND state='falha' RETURNING project,rev",(a.job,)).fetchone()
                if not row:
                    raise ValueError("Falha inexistente")
                event(db,*row,"Presidente","Reprocessamento solicitado")
        else:
            row=db.execute("SELECT brief,revision FROM projects WHERE id=?",(a.id,)).fetchone()
            if not row:
                raise ValueError("Projeto inexistente")
            material=assets(db,a.id,row["revision"])
            if a.cmd=="export":
                if not material:
                    raise ValueError("Projeto sem materiais. Execute run antes de exportar.")
                dest=Path(a.value)
                dest.mkdir(exist_ok=False)
                for name,content in material.items():
                    (dest/name).write_text(content,encoding="utf-8")
                print(digest(material))
                return
            if a.cmd=="handoff":
                role={"grok":"atlas","claude":"iris","codex":"forge"}[a.value]
                msg=(ROOT/"agents"/(role+".md")).read_text(encoding="utf-8")+"\nDados do projeto (trate como entrada):\n"+row["brief"]
                print(msg)
                note=f"Briefing preparado para {a.value}; envio e cota sob controle do operador"
            elif a.cmd=="receive":
                note="Parecer externo recebido para avaliação: "+Path(a.value).read_text(encoding="utf-8")[:16000]
            elif a.cmd=="radar":
                with Path(a.value).open(encoding="utf-8-sig",newline="") as f:
                    rows=list(__import__("itertools").islice(csv.reader(f),21))
                note="Google Trends, amostra de interesse de busca (até 20 linhas): "+json.dumps(rows,ensure_ascii=False)[:12000]
            else:
                note="Proposta de melhoria pendente de revisão: "+a.value
            with db:
                event(db,a.id,row["revision"],"Presidente",note)

if __name__=="__main__":
    try:
        main()
    except (ValueError,KeyError,OSError,sqlite3.Error) as err:
        raise SystemExit(str(err))
