"""Unidade de trabalho transacional. Todos os materiais ficam no snapshot SQLite."""
import hashlib
import json
import sqlite3
from pathlib import Path
from product.reconcile import compare, load

ROOT = Path(__file__).resolve().parent
STAGES = ("Atlas", "Forge", "Íris")


def connect(path):
    db = sqlite3.connect(path, timeout=30)
    db.row_factory = sqlite3.Row
    db.executescript("""
    PRAGMA foreign_keys=ON;
    CREATE TABLE IF NOT EXISTS projects(id INTEGER PRIMARY KEY, brief TEXT NOT NULL,
      state TEXT NOT NULL DEFAULT 'aberto', revision INTEGER NOT NULL DEFAULT 1);
    CREATE TABLE IF NOT EXISTS jobs(id INTEGER PRIMARY KEY, project INTEGER REFERENCES projects,
      rev INTEGER, stage INTEGER, state TEXT DEFAULT 'pendente', error TEXT, UNIQUE(project,rev,stage));
    CREATE TABLE IF NOT EXISTS assets(project INTEGER REFERENCES projects, rev INTEGER,
      name TEXT, content TEXT NOT NULL, PRIMARY KEY(project,rev,name));
    CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY, ts TEXT DEFAULT CURRENT_TIMESTAMP,
      project INTEGER, rev INTEGER, actor TEXT, message TEXT);
    """)
    return db


def event(db, p, rev, actor, msg):
    db.execute("INSERT INTO events(project,rev,actor,message) VALUES(?,?,?,?)", (p,rev,actor,msg))


def validate(brief):
    for key in ("titulo","comprador","hipotese","teste"):
        if not isinstance(brief.get(key), str) or not brief[key].strip():
            raise ValueError("Campo obrigatório: " + key)
    if not isinstance(brief.get("fontes"), list) or not brief["fontes"] or not all(isinstance(s,str) and s.startswith("https://") for s in brief["fontes"]):
        raise ValueError("Informe fontes HTTPS")
    price = brief.get("preco_proposto_brl")
    if type(price) is not int or price <= 0:
        raise ValueError("Informe preço proposto inteiro positivo")


def snapshot_plugin(db,brief):
    from plugins import setup
    brief=dict(brief)
    brief.pop("_manifest",None)
    if brief.get("plugin"):
        setup(db)
        row=db.execute("SELECT body FROM plugins WHERE id=? AND active=1",(brief["plugin"],)).fetchone()
        if not row:
            raise ValueError("Plugin inativo ou ausente")
        brief["_manifest"]=json.loads(row[0])
    return brief


def create(db, brief):
    validate(brief)
    with db:
        db.execute("BEGIN IMMEDIATE")
        if db.execute("SELECT count(*) FROM projects WHERE state NOT IN ('rejeitado','suspenso')").fetchone()[0] >= 5:
            raise ValueError("Cinco experimentos ativos")
        brief=snapshot_plugin(db,brief)
        p = db.execute("INSERT INTO projects(brief) VALUES(?)",(json.dumps(brief,ensure_ascii=False),)).lastrowid
        db.execute("INSERT INTO jobs(project,rev,stage) VALUES(?,1,0)",(p,))
        event(db,p,1,"Presidente","Experimento aberto")
        return p


def assets(db,p,r):
    return dict(db.execute("SELECT name,content FROM assets WHERE project=? AND rev=? ORDER BY name",(p,r)))


def digest(material):
    return hashlib.sha256(json.dumps(material,sort_keys=True,ensure_ascii=False).encode()).hexdigest()


def produce(stage,b,prior):
    if stage == 0:
        return {"dossie.md": f"# {b['titulo']}\n\nComprador: {b['comprador']}\n\nHipótese: {b['hipotese']}\n\n" +
                "\n".join(b["fontes"]) + "\n\nValidação proposta: " + b["teste"]}
    if stage == 1:
        if "dossie.md" not in prior:
            raise ValueError("Dossiê ausente")
        if "_manifest" in b:
            return {"proposta.md":b["_manifest"]["modelo"].format_map(b)}
        result = compare(load(ROOT/"examples/vendas.csv"),load(ROOT/"examples/extrato.csv"))
        return {"demonstracao.json":json.dumps(result,indent=2,ensure_ascii=False),
                "reconcile.py":(ROOT/"product/reconcile.py").read_text(encoding="utf-8"),
                "oferta.md":f"# Piloto de conciliação CSV\n\nPara {b['comprador']}. Entrega: conferência por identificador único, relatório de divergências e orientação de uso. Entrada: dois CSVs id,valor. Exige identificadores únicos e mesma moeda.\n\nPreço experimental: R$ {b['preco_proposto_brl']}. Prazo a combinar após verificação dos arquivos.\n\n{b['teste']}"}
    if "_manifest" in b:
        if not prior.get("proposta.md","").strip() or not prior.get("dossie.md"):
            raise ValueError("Entrega incompleta")
        return {"auditoria.md":f"Proposta e dossiê presentes. Template {b['plugin']} v{b['_manifest']['versao']}. Revisão técnica do escopo e aceite comercial pendentes."}
    states = [row["resultado"] for row in json.loads(prior["demonstracao.json"])]
    if sorted(states) != sorted(["confere","divergente","somente_extrato","somente_vendas"]):
        raise ValueError("Demonstração falhou")
    return {"auditoria.md":"Quatro casos conferidos em dados sintéticos. Oferta e script disponíveis. Pagamento, autorização de publicação e redução de tempo ainda dependem de evidência."}


def step(db):
    with db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("""SELECT j.*, p.brief FROM jobs j JOIN projects p ON p.id=j.project
          WHERE j.state='pendente' AND p.state='aberto' AND j.rev=p.revision ORDER BY j.id LIMIT 1""").fetchone()
        if not row:
            return False
        p,r,s = row["project"],row["rev"],row["stage"]
        try:
            output = produce(s,json.loads(row["brief"]),assets(db,p,r))
        except (ValueError, KeyError, OSError) as e:
            db.execute("UPDATE jobs SET state='falha',error=? WHERE id=?",(str(e),row["id"]))
            event(db,p,r,STAGES[s],"Falha: "+str(e))
            return True
        db.executemany("INSERT INTO assets VALUES(?,?,?,?)",[(p,r,k,v) for k,v in output.items()])
        db.execute("UPDATE jobs SET state='concluído',error=NULL WHERE id=?",(row["id"],))
        event(db,p,r,STAGES[s],"Entregou "+", ".join(output))
        if s+1 < len(STAGES):
            db.execute("INSERT INTO jobs(project,rev,stage) VALUES(?,?,?)",(p,r,s+1))
        else:
            db.execute("UPDATE projects SET state='revisão' WHERE id=?",(p,))
        return True


def review_hash(p,rev,material):
    return digest([p,rev,material])


def decide(db,p,expected,action,note):
    if action not in ("aprovado","rejeitado","revisar","suspenso") or not note.strip():
        raise ValueError("Decisão ou justificativa inválida")
    with db:
        db.execute("BEGIN IMMEDIATE")
        row=db.execute("SELECT * FROM projects WHERE id=?",(p,)).fetchone()
        if not row or row["state"] != "revisão" or expected != review_hash(p,row["revision"],assets(db,p,row["revision"])):
            raise ValueError("Atualize o painel: materiais ou estado divergentes")
        db.execute("UPDATE projects SET state=? WHERE id=?",(action,p))
        event(db,p,row["revision"],"Presidente",f"{action}: {note} [{expected}]")


def revise(db,p,brief):
    validate(brief)
    with db:
        db.execute("BEGIN IMMEDIATE")
        row=db.execute("SELECT * FROM projects WHERE id=?",(p,)).fetchone()
        if not row or row["state"] not in ("revisar","aprovado"):
            raise ValueError("Requer revisão solicitada ou nova edição de material aprovado")
        brief=snapshot_plugin(db,brief)
        rev=row["revision"]+1
        db.execute("UPDATE projects SET state='aberto',revision=?,brief=? WHERE id=?",(rev,json.dumps(brief),p))
        db.execute("INSERT INTO jobs(project,rev,stage) VALUES(?,?,0)",(p,rev))
        event(db,p,rev,"Presidente","Nova versão exige aprovação")
