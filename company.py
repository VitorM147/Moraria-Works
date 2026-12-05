import argparse, sqlite3
from contextlib import closing

def connect(path):
    db=sqlite3.connect(path)
    db.execute("CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY, title TEXT NOT NULL, state TEXT NOT NULL DEFAULT 'pending' CHECK(state IN ('pending','done')))")
    db.commit()
    return db

def add(db,title):
    if not title.strip(): raise ValueError('Título vazio')
    with db: return db.execute('INSERT INTO tasks(title) VALUES (?)',(title,)).lastrowid

def done(db,id):
    with db:
        return db.execute("UPDATE tasks SET state='done' WHERE id=? AND state='pending'",(id,)).rowcount

def main():
    p=argparse.ArgumentParser(); p.add_argument('--db',default='company.sqlite'); sub=p.add_subparsers(dest='cmd',required=True)
    sub.add_parser('init'); sub.add_parser('list'); sub.add_parser('add').add_argument('title'); sub.add_parser('done').add_argument('id',type=int)
    a=p.parse_args()
    with closing(connect(a.db)) as db:
        if a.cmd=='add': print(add(db,a.title))
        elif a.cmd=='done': print(done(db,a.id))
        elif a.cmd=='list':
            for r in db.execute('SELECT id,title,state FROM tasks ORDER BY id'): print(*r,sep=' | ')
if __name__=='__main__': main()
