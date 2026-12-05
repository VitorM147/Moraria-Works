"""Compatibility entry point; legacy task helpers remain for existing databases/tests."""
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
    from operate import main as operate_main
    operate_main()

if __name__ == "__main__":
    main()
