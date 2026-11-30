"""Load NTPF outpatient (OP) waiting-list open data into SQLite.
Source: https://www.ntpf.ie/waiting-list-data/open-data/ (OP Waiting List by Hospital / by Speciality 2026).
Run: python load_data.py   (uses the CSVs in this folder; pass --download to refetch them first)."""
import csv, sqlite3, sys, urllib.request
from datetime import datetime
BASE = "https://www.ntpf.ie/app/uploads/2026/11/"
FILES = {"OP_by_hospital_2026.csv": "OpenData_OPNational01_2026.csv",
         "OP_by_speciality_2026.csv": "OpenData_OPNational02_2026.csv"}
if "--download" in sys.argv:
    for local, remote in FILES.items():
        req = urllib.request.Request(BASE + remote, headers={"User-Agent": "Mozilla/5.0"})
        open(local, "wb").write(urllib.request.urlopen(req).read())
def num(x): return int(x.replace(",", ""))   # CSV uses "28,044" style numbers
con = sqlite3.connect("ntpf.db"); cur = con.cursor()
cur.executescript("""
DROP TABLE IF EXISTS op_hospital; DROP TABLE IF EXISTS op_specialty;
CREATE TABLE op_hospital (snapshot_date TEXT, adult_child TEXT, hospital TEXT,
  m0_6 INT, m6_12 INT, m12_18 INT, m18_plus INT, total INT);
CREATE TABLE op_specialty (snapshot_date TEXT, adult_child TEXT, specialty TEXT,
  m0_6 INT, m6_12 INT, m12_18 INT, m18_plus INT, total INT);""")
for path, table in (("OP_by_hospital_2026.csv", "op_hospital"), ("OP_by_speciality_2026.csv", "op_specialty")):
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = csv.reader(f); next(rows)
        for r in rows:
            d = datetime.strptime(r[0], "%d/%m/%Y").strftime("%Y-%m-%d")   # ISO dates sort correctly
            cur.execute(f"INSERT INTO {table} VALUES (?,?,?,?,?,?,?,?)", [d, r[1], r[2]] + [num(x) for x in r[3:8]])
con.commit()
for t in ("op_hospital", "op_specialty"):
    print(t, cur.execute(f"SELECT COUNT(*), MIN(snapshot_date), MAX(snapshot_date) FROM {t}").fetchone())
