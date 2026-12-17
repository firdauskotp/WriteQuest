#!/usr/bin/env python3
"""Optional WriteQuest local Python/SQLite backend. Python 3.9+, no packages.
This loopback-only classroom demonstration stores anonymous assessment summaries,
not student writing, nicknames or teacher feedback. It is not a production server.
"""
import argparse
import csv
import io
import json
import re
import sqlite3
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
STATIC = {"":"index.html","index.html":"index.html","styles.css":"styles.css","content.js":"content.js","app.js":"app.js"}
TYPES = {".html":"text/html; charset=utf-8",".css":"text/css; charset=utf-8",".js":"text/javascript; charset=utf-8"}
ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,99}$")
RUBRIC = {"content","organization","vocabulary","grammar"}
DB = None

def initialize():
    DB.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB) as c:
        c.execute("""CREATE TABLE IF NOT EXISTS attempts (
            id TEXT PRIMARY KEY, learner_id TEXT NOT NULL, mission_id TEXT NOT NULL,
            kind TEXT NOT NULL, mode TEXT NOT NULL, completed_at TEXT NOT NULL,
            seconds INTEGER NOT NULL, timed_out INTEGER NOT NULL, score INTEGER,
            words INTEGER, rubric_total INTEGER, rubric_scores TEXT, received_at TEXT NOT NULL
        )""")

def is_int(v,lo,hi):
    return type(v) is int and lo<=v<=hi

def valid_id(v):
    return isinstance(v,str) and ID.fullmatch(v) is not None

def valid_date(v):
    try:
        return isinstance(v,str) and len(v)<=40 and datetime.fromisoformat(v.replace("Z","+00:00")).tzinfo is not None
    except ValueError:
        return False

def valid_attempt(d):
    if not isinstance(d,dict) or not valid_id(d.get("id")) or not valid_id(d.get("learnerId")):
        return False
    mid=d.get("missionId")
    if not isinstance(mid,str) or not re.fullmatch("[1-8][abc]",mid):
        return False
    expected="drill" if mid.endswith("a") else "writing"
    if d.get("kind")!=expected or d.get("mode") not in ("practice","challenge"):
        return False
    if not valid_date(d.get("date")) or not is_int(d.get("seconds"),0,31536000) or type(d.get("timedOut")) is not bool:
        return False
    if expected=="drill":
        return is_int(d.get("score"),0,100) and d["score"]%20==0 and d.get("words") is None
    return d.get("score") is None and is_int(d.get("words"),0,12000)

def valid_grade(d):
    if not isinstance(d,dict) or not valid_id(d.get("id")) or not valid_id(d.get("learnerId")):
        return False
    scores=d.get("scores")
    return (isinstance(scores,dict) and set(scores)==RUBRIC and
            all(is_int(v,0,4) for v in scores.values()) and is_int(d.get("total"),0,16) and sum(scores.values())==d["total"])

class Handler(BaseHTTPRequestHandler):
    def send_data(self, code, body, content_type, extra=None):
        self.send_response(code)
        self.send_header("Content-Type",content_type)
        self.send_header("Content-Length",str(len(body)))
        self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Referrer-Policy","no-referrer")
        self.send_header("X-Frame-Options","DENY")
        if extra:
            for k,v in extra.items(): self.send_header(k,v)
        self.end_headers()
        if self.command!="HEAD": self.wfile.write(body)
    def reply(self,status,data):
        self.send_data(status,json.dumps(data).encode(),"application/json; charset=utf-8")
    def do_HEAD(self):
        self.do_GET()
    def do_GET(self):
        path=urlsplit(self.path).path
        if path=="/api/health":
            return self.reply(200,{"app":"writequest","status":"ok"})
        if path=="/api/attempts.csv":
            with sqlite3.connect(DB) as c:
                rows=c.execute("""SELECT learner_id,mission_id,kind,mode,completed_at,seconds,timed_out,
                    score,words,rubric_total,rubric_scores,received_at FROM attempts ORDER BY received_at DESC""").fetchall()
            out=io.StringIO()
            writer=csv.writer(out)
            writer.writerow(["Anonymous learner ID","Mission","Kind","Mode","Completed date","Time seconds","Timed out","Drill score (%)","Words","Rubric total (/16)","Rubric scores","Received date"])
            writer.writerows(rows)
            return self.send_data(200,out.getvalue().encode("utf-8-sig"),"text/csv; charset=utf-8",{"Content-Disposition":'attachment; filename="writequest-server-summary.csv"'})
        name=STATIC.get(path.lstrip("/"))
        if not name:
            return self.reply(404,{"error":"Not found"})
        f=ROOT/name
        self.send_data(200,f.read_bytes(),TYPES[f.suffix])
    def do_POST(self):
        path=urlsplit(self.path).path
        if path not in ("/api/attempts","/api/grades"):
            return self.reply(404,{"error":"Not found"})
        host=self.headers.get("Host","")
        origin=self.headers.get("Origin")
        if not re.fullmatch(r"127\.0\.0\.1:\d+|localhost:\d+",host) or (origin and origin!="http://"+host):
            return self.reply(403,{"error":"Origin not allowed"})
        if self.headers.get_content_type()!="application/json":
            return self.reply(415,{"error":"JSON required"})
        try:
            length=int(self.headers.get("Content-Length","0"))
            if not 0<length<=16384:
                return self.reply(400,{"error":"Invalid request length"})
            data=json.loads(self.rfile.read(length))
        except (ValueError,UnicodeDecodeError):
            return self.reply(400,{"error":"Invalid JSON"})
        if path=="/api/attempts":
            if not valid_attempt(data):
                return self.reply(400,{"error":"Invalid attempt"})
            with sqlite3.connect(DB) as c:
                c.execute("INSERT OR IGNORE INTO attempts VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                  (data["id"],data["learnerId"],data["missionId"],data["kind"],data["mode"],data["date"],
                   data["seconds"],int(data["timedOut"]),data.get("score"),data.get("words"),None,None,datetime.now(timezone.utc).isoformat()))
            return self.reply(200,{"ok":True})
        if not valid_grade(data):
            return self.reply(400,{"error":"Invalid grade"})
        with sqlite3.connect(DB) as c:
            changed=c.execute("""UPDATE attempts SET rubric_total=?, rubric_scores=?
                WHERE id=? AND learner_id=? AND kind='writing'""",
                (data["total"],json.dumps(data["scores"]),data["id"],data["learnerId"])).rowcount
        return self.reply(200,{"ok":True,"matched":bool(changed)})

def main():
    global DB
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port",type=int,default=8001)
    parser.add_argument("--db",type=Path,default=Path.home()/".writequest"/"attempts.sqlite3")
    args=parser.parse_args()
    DB=args.db.expanduser().resolve()
    initialize()
    server=ThreadingHTTPServer(("127.0.0.1",args.port),Handler)
    print(f"WriteQuest running at http://127.0.0.1:{args.port}",flush=True)
    print(f"Local anonymous summary database: {DB}",flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:server.server_close()

if __name__=="__main__":
    main()
