import csv
from pathlib import Path
p=Path(__file__).parent
# Gusella & Orlando (2022), Tables 2–5, impulses 1,2,3 only.
# Zone labels follow paper discussion: sensor A upright, adjacent upright, sensor B upright.
rows=[('HT1_base',7,1.6,2.5,3.5,2.1,10.2),('HT2_base',15.3,4,3.4,3.9,3,20.9),('HT1_level1',38.7,4.5,10.8,13.7,3.5,32.2),('HT2_level1',38,3.3,12.4,13.1,4.1,32.1)]
with (p/'published_reanalysis.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['test','impulse','zone','peak_a','peak_b','ratio_a_b','rule_prediction'])
 for test,*v in rows:
  for i,zone in enumerate('AMB'):
   a,b=v[2*i:2*i+2];r=a/b;pred='A' if r>2 else 'B' if r<.5 else 'M';w.writerow([test,i+1,zone,a,b,round(r,6),pred]);assert pred==zone
print('12/12 post-hoc descriptive separation; no held-out validation; same load configuration.')
