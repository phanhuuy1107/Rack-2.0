"""Summary of P01 results including invalid events as failures."""
import csv,sys
from pathlib import Path
from collections import Counter
methods=("peak100","energy100","energy5","energy20"); zones=("A","M","B")
with open(sys.argv[1],encoding="utf-8-sig") as f: rows=list(csv.DictReader(f))
assert len(rows)==108 and len({r["trial_id"] for r in rows})==108,"Incomplete or duplicate test set"
out=[]
for load in ("empty","balanced","asymmetric"):
    data=[r for r in rows if r["load"]==load]; assert len(data)==36
    for m in methods:
        cm=Counter((r["zone"],r[m+"_pred"] if r["valid"]=="1" else "FAIL") for r in data)
        correct=sum(cm[z,z] for z in zones); valid=sum(r["valid"]=="1" for r in data)
        f1=[]
        for z in zones:
            tp=cm[z,z]; fp=sum(cm[x,z] for x in zones if x!=z); fn=sum(cm[z,x] for x in (*zones,"FAIL") if x!=z)
            f1.append(2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 0)
        row=dict(load=load,method=m,n=36,valid=valid,correct=correct,accuracy=correct/36,macro_f1=sum(f1)/3)
        for z in zones:
            for pred in (*zones,"FAIL"): row[z+"_"+pred]=cm[z,pred]
        out.append(row); print(load,m,correct,"/36",round(row["accuracy"]*100,2),"%")
p=Path(sys.argv[1]).with_name("summary_by_load.csv")
with p.open("w",newline="",encoding="utf-8") as f:
    w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
