"""Coleta pontual do RSS público do Trends; grava somente sinais de popularidade."""
import argparse
from contextlib import closing
import hashlib
import http.client
import sqlite3
import xml.etree.ElementTree as ET
from engine import connect

def ingest(db,data,geo):
    if len(data)>1_000_000 or b"<!DOCTYPE" in data.upper():
        raise ValueError("Feed inválido")
    channel=ET.fromstring(data).find("channel")
    if channel is None:
        raise ValueError("Canal RSS ausente")
    count=0
    with db:
        db.execute("""CREATE TABLE IF NOT EXISTS signals(id TEXT PRIMARY KEY,geo TEXT,title TEXT,source_date TEXT,
                      observed TEXT DEFAULT CURRENT_TIMESTAMP)""")
        for item in channel.findall("item")[:100]:
            title=item.findtext("title","").strip()[:240]
            day=item.findtext("pubDate","").strip()[:100]
            if title:
                key=hashlib.sha256(repr((geo,title,day)).encode()).hexdigest()
                count+=db.execute("INSERT OR IGNORE INTO signals(id,geo,title,source_date) VALUES(?,?,?,?)",(key,geo,title,day)).rowcount
    return count

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--geo",choices=["BR","US","PT","GB"],default="BR")
    p.add_argument("--db",default="company.sqlite")
    p.add_argument("--list",action="store_true")
    a=p.parse_args()
    with closing(connect(a.db)) as db:
        if a.list:
            if db.execute("SELECT 1 FROM sqlite_master WHERE name='signals'").fetchone():
                for row in db.execute("SELECT geo,title,source_date FROM signals ORDER BY observed DESC LIMIT 100"):
                    print(*row,sep=" | ")
        else:
            with closing(http.client.HTTPSConnection("trends.google.com",timeout=15)) as client:
                client.request("GET","/trending/rss?geo="+a.geo,headers={"User-Agent":"MorariaWorks/0.2"})
                resp=client.getresponse()
                if resp.status!=200:
                    raise SystemExit(f"Trends HTTP {resp.status}; importar CSV com operate.py radar")
                print(ingest(db,resp.read(1_000_001),a.geo),"novos sinais")
