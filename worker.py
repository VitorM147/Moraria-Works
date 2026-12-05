"""Consome a fila local e dorme quando ocioso. Sem chamadas de modelo."""
from contextlib import closing
import argparse
import time
from engine import connect,step

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db",default="company.sqlite")
    args=p.parse_args()
    try:
        with closing(connect(args.db)) as db:
            while True:
                if not step(db):
                    time.sleep(3)
    except KeyboardInterrupt:
        pass
