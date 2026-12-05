"""Livro-caixa gerencial local em centavos. Registro manual, sem movimentação bancária."""
import argparse
from contextlib import closing
from datetime import date
from engine import connect,event

TYPES=("recebimento","reembolso","custo_fixo","custo_variavel")
def setup(db):
    db.execute("""CREATE TABLE IF NOT EXISTS ledger(ref TEXT PRIMARY KEY, project INTEGER NOT NULL REFERENCES projects,
       day TEXT NOT NULL, kind TEXT NOT NULL, cents INTEGER NOT NULL CHECK(cents>0))""")

def report(db,month):
    date.fromisoformat(month+"-01")
    sums=dict(db.execute("SELECT kind,sum(cents) FROM ledger WHERE substr(day,1,7)=? GROUP BY kind",(month,)))
    values={key:sums.get(key,0) for key in TYPES}
    profit=values["recebimento"]-sum(values[k] for k in TYPES[1:])
    return dict(**values,resultado_de_caixa=profit)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db",default="company.sqlite")
    s=p.add_subparsers(dest="cmd",required=True)
    add=s.add_parser("registrar")
    add.add_argument("project",type=int)
    add.add_argument("dia",type=date.fromisoformat)
    add.add_argument("tipo",choices=TYPES)
    add.add_argument("centavos",type=int)
    add.add_argument("ref",help="Referência única do comprovante, sem dados pessoais")
    s.add_parser("mes").add_argument("ano_mes")
    a=p.parse_args()
    with closing(connect(a.db)) as db:
        setup(db)
        if a.cmd=="mes":
            for key,n in report(db,a.ano_mes).items():
                print(f"{key}: R$ {n/100:.2f}")
        else:
            with db:
                db.execute("INSERT INTO ledger VALUES(?,?,?,?,?)",(a.ref,a.project,str(a.dia),a.tipo,a.centavos))
                r=db.execute("SELECT revision FROM projects WHERE id=?",(a.project,)).fetchone()[0]
                event(db,a.project,r,"Presidente",f"Lançamento manual {a.tipo}, comprovante {a.ref}")
