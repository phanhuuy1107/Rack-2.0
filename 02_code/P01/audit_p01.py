"""Validate frozen schedule and signal file availability; not an instrument QC."""
import csv, sys
from pathlib import Path
root=Path(__file__).resolve().parent
def read(p):
    with p.open(encoding="utf-8-sig",newline="") as f: return list(csv.DictReader(f))
a,b=read(root/"trials_original.csv"),read(root/"trials.csv")
keys=("trial_id","split","load","zone","point","energy","repeat")
assert len(a)==len(b)==126,"Expected 126 rows"
assert len({r["trial_id"] for r in b})==126,"Duplicate ID"
assert all(tuple(x[k] for k in keys)==tuple(y[k] for k in keys) for x,y in zip(a,b)),"Frozen design changed"
errors=[]; pending=0
for r in b:
    s=r["status"]; i=r["trial_id"]
    if s not in ("OK","FAIL","PENDING"): errors.append(i+" invalid status")
    if s=="PENDING": pending+=1
    if s=="OK" and not (root/"signals"/(i+".csv")).is_file(): errors.append(i+" missing signal")
    if s=="FAIL" and not r["note"].strip(): errors.append(i+" missing failure reason")
print("Schedule OK; pending:",pending,"errors:",len(errors))
for x in errors: print(x)
if errors or pending: sys.exit("Not ready for final pilot analysis")
print("PASS schedule and file checks; manual hardware QC still required")
