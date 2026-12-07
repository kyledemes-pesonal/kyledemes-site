"""Validate v3: precision samples from S and from T-only; recall against the 26 journals and the 14 topics."""
from oa import get, count
from defs import *
from kwdefs import *
from dcount import *
import json
out={'D':dcount(Y10),'S':count(f'{S},{ART},{Y10}'),'T':count(f'{T},{ART},{Y10}')}
for lab,F in [('journal',JOUR_F),('topic',CORE_F)]:
    n=count(f'{F},{ART},{Y10}')
    hit=count(f'{S},{F},{ART},{Y10}')+count(f'{T},{F},{ART},{Y10}')-count(f'{S},{T},{F},{ART},{Y10}')
    out['recall_'+lab]=hit/n
print(out,flush=True)
smp={}
r=get('/works',filter=f'{S},{ART},{Y10}',sample=150,seed=31,per_page=150,select='id,title'); smp['S']=[(w['id'].split('/')[-1],w['title']) for w in r['results']]
r=get('/works',filter=f'{T},{ART},{Y10}',sample=150,seed=32,per_page=150,select='id,title'); smp['T']=[(w['id'].split('/')[-1],w['title']) for w in r['results']]
json.dump({'counts':out,'samples':smp},open('../results/kw_validation_v3.json','w'),indent=1)
with open('../checks/label_input_v3.tsv','w') as f:
    f.write('set\tid\ttitle\n')
    for lab,ws in smp.items():
        for i,t in ws: f.write(f"{lab}\t{i}\t{(t or '').replace(chr(9),' ').replace(chr(10),' ')}\n")
