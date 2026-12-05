"""Priorização transparente. Cada nota é julgamento humano; fontes ficam no histórico."""
import argparse
import json
import math
from contextlib import closing
from pathlib import Path
from engine import connect,event
CRITERIA=("demanda","disposicao_pagamento","velocidade_venda","baixo_custo","margem",
          "distribuicao","automacao","baixa_concorrencia","baixa_dependencia","recorrencia",
          "escala","baixo_risco")

def score(data):
    if set(data)!=set(CRITERIA):
        raise ValueError("Preencha todos os 12 critérios")
    if any(type(v) not in (int,float) or not math.isfinite(v) or not 0<=v<=10 for v in data.values()):
        raise ValueError("Notas devem estar entre 0 e 10")
    return round(sum(data.values())/len(CRITERIA),2)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("id",type=int)
    p.add_argument("arquivo")
    p.add_argument("--db",default="company.sqlite")
    a=p.parse_args()
    data=json.loads(Path(a.arquivo).read_text(encoding="utf-8"))
    value=score(data)
    with closing(connect(a.db)) as db,db:
        row=db.execute("SELECT revision FROM projects WHERE id=?",(a.id,)).fetchone()
        if not row:
            raise ValueError("Projeto inexistente")
        event(db,a.id,row[0],"Comitê",f"Priorização humana {value}/10: "+json.dumps(data,ensure_ascii=False))
    print(value)
