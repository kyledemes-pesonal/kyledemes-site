"""Precision read for the parts U adds beyond keywords: random topic-set and journal-set articles NOT matched by S or T."""
from oa import get
from defs import *
from union import SETS
import json
out=[]
for lab,seed in [('P',41),('J',42)]:
    r=get('/works',filter=f'{SETS[lab]},{ART},{Y10}',sample=200,seed=seed,per_page=200,select='id,title')
    ids=[w['id'].split('/')[-1] for w in r['results']]; inK=set()
    for i in range(0,len(ids),50):
        for k in 'ST':
            rr=get('/works',filter=f'openalex:{"|".join(ids[i:i+50])},{SETS[k]}',per_page=50,select='id')
            inK|={x['id'].split('/')[-1] for x in rr['results']}
    rest=[w for w in r['results'] if w['id'].split('/')[-1] not in inK][:120]
    print(lab,'sampled 200; not in keywords',len([1 for w in r['results'] if w['id'].split('/')[-1] not in inK]))
    out+=[(lab+'only',w['id'].split('/')[-1],w['title']) for w in rest]
with open('../checks/label_input_union.tsv','w') as f:
    f.write('set\tid\ttitle\n')
    for s,i,t in out: f.write(f"{s}\t{i}\t{(t or '').replace(chr(9),' ').replace(chr(10),' ')}\n")
