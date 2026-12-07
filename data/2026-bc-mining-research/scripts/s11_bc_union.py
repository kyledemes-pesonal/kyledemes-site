"""Every BC mining research article (U = S or T or P or J), 2000-2025, with metadata and area (theme) tags.
BC = any author at one of the institutions OpenAlex places in British Columbia (results/bc_institutions.json).
Articles found through several parts or institution chunks are kept once (keyed by work id).
-> results/bc_works_union.json. This file holds article-level records with authorships: keep it private
(the public data folder ships only the aggregates made from it)."""
from oa import get
from defs import ART
from union import SETS
from themes import THEMES, theme_filter
import json, collections, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.makedirs('../works', exist_ok=True)
YALL = 'publication_year:2000-2025'
CHUNK = 40   # institution ids per call: keeps the longest filter under the API's length limit
allbc = [o['id'] for o in json.load(open('../results/bc_institutions.json'))]
CH = ['authorships.institutions.lineage:' + '|'.join(allbc[i:i + CHUNK]) for i in range(0, len(allbc), CHUNK)]
SEL = ('id,doi,title,publication_year,primary_location,authorships,cited_by_count,citation_normalized_percentile,'
       'fwci,primary_topic,countries_distinct_count,institutions_distinct_count')


def pages(flt, select):
    cursor = '*'
    while cursor:
        r = get('/works', filter=flt, per_page=200, cursor=cursor, select=select)
        yield from r['results']
        cursor = r['meta'].get('next_cursor')
        if not r['results']:
            break


works = {}
for lab in 'STPJ':
    for L in CH:
        for w in pages(f'{SETS[lab]},{ART},{YALL},{L}', SEL):
            wid = w['id'].split('/')[-1]
            w = works.setdefault(wid, {**w, '_via': [], '_tags': []})
            if lab not in w['_via']:
                w['_via'].append(lab)
    print('part', lab, 'running total', len(works), flush=True)
for t in THEMES:
    hit = set()
    for lab in 'STPJ':
        for L in CH:
            hit |= {w['id'].split('/')[-1] for w in pages(f'{SETS[lab]},{theme_filter(t)},{ART},{YALL},{L}', 'id')}
    for wid in hit & set(works):
        works[wid]['_tags'].append('theme:' + t)
    print(t, len(hit & set(works)), flush=True)
json.dump({'works': works}, open('../works/bc_works_union.json', 'w'))
y = collections.Counter(w['publication_year'] for w in works.values() if 2016 <= w['publication_year'] <= 2025)
print('BC 2016-2025', sum(y.values()), sorted(y.items()))
