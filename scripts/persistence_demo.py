"""Real SQLite persistence test across independent processes; not MySQL/Kubernetes."""
import sqlite3, tempfile, pathlib, subprocess, sys, shutil
def write(path):
 with sqlite3.connect(path) as db:
  db.execute("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, name TEXT)")
  db.execute("INSERT INTO users(name) VALUES (?)",("Alice",))
def read(path):
 if not pathlib.Path(path).exists():
  print("No database file"); return
 with sqlite3.connect(path) as db:
  rows=db.execute("SELECT * FROM users").fetchall()
  print("Rows:",rows)
  assert rows==[(1,"Alice")]
if len(sys.argv)==3:
 (write if sys.argv[1]=="write" else read)(sys.argv[2])
else:
 with tempfile.TemporaryDirectory() as t:
  root=pathlib.Path(t)
  volatile=root/"ephemeral";volatile.mkdir()
  stable=root/"persistent";stable.mkdir()
  def call(action,db):
   subprocess.run([sys.executable,__file__,action,str(db)],check=True)
  print("LOCAL DEMO: SQLite, not MySQL or Kubernetes",flush=True)
  print("Ephemeral directory: write Alice, then remove directory",flush=True)
  call("write",volatile/"demo.db");call("read",volatile/"demo.db")
  shutil.rmtree(volatile);call("read",volatile/"demo.db")
  print("Persistent directory: independent writer and reader processes",flush=True)
  call("write",stable/"demo.db");call("read",stable/"demo.db")
  print("Restart reader using same file",flush=True)
  call("read",stable/"demo.db")
  print("PASS: Alice persisted across separate processes",flush=True)
