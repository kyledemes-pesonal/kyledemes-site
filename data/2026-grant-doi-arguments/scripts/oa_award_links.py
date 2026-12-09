"""All from OpenAlex, covering closed papers too. For each focus funder and year: a random sample (seed 42, up to 600) of
the funder's articles and reviews, and whether OpenAlex links the paper to one of that funder's grants: any award
record, and an award that is a real grant (from the funder's own data or grant-DOI records, or whose id matches one).
Usage: oa_award_links.py [--tag TAG] [funder ...]. Run for all 19 on 7 Dec 2026, and on 8 Dec, after OpenAlex's fix,
as `oa_award_links.py --tag 20261208 wwtf fwf eu` (writes results/oa_award_links_by_year_20261208.csv)."""
import sys, os, json, gzip, csv, urllib.parse
sys.path.insert(0, os.path.dirname(__file__))
from common import FUNDERS, HERE, oa
import match
from concurrent.futures import ThreadPoolExecutor
YEARS = range(2014, 2027); N = 600
args = sys.argv[1:]; TAG = ''
if args[:1] == ['--tag']: TAG, args = '_' + args[1], args[2:]
ONLY = args or list(FUNDERS)
REG = {}
for s in ONLY:
    p = f'{HERE}/data/registry_ids/{s}.json.gz'
    REG[s] = {a['id'].split('/')[-1] for a in json.load(gzip.open(p, 'rt'))['registry']} if os.path.exists(p) else set()
def run(fy):
    s, y = fy; f = FUNDERS[s]; ids, _ = match.load(s); fset = {'https://openalex.org/' + x for x in f['oa']}
    flt = f"funders.id:{'|'.join(f['oa'])},publication_year:{y},type:article|review"
    works = []
    for page in (1, 2, 3):
        r = oa('works?' + urllib.parse.urlencode({'filter': flt, 'sample': N, 'seed': 42, 'per_page': 200, 'page': page, 'select': 'id,awards'}, safe=':,|'))
        if not r or not r['results']: break
        works += r['results']
    n = len(works); anyaw = real = 0
    for w in works:
        aw = [a for a in w.get('awards') or [] if a.get('funder_id') in fset]
        if aw: anyaw += 1
        if any(a['id'].split('/')[-1] in REG[s] or match.norm(a.get('funder_award_id') or '') in ids for a in aw): real += 1
    return dict(funder=s, year=y, sampled=n, pct_linked_any_award=round(100*anyaw/n, 1) if n else None,
                pct_linked_real_grant=round(100*real/n, 1) if n else None)
for s in ONLY: match.load(s)
with ThreadPoolExecutor(6) as ex: rows = list(ex.map(run, [(s, y) for s in ONLY for y in YEARS]))
with open(f'{HERE}/results/oa_award_links_by_year{TAG}.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print('pct linked to a real grant of the funder'); print('funder'.ljust(9), ' '.join(str(y)[2:].rjust(5) for y in YEARS))
for s in ONLY: print(s.ljust(9), ' '.join(str(r['pct_linked_real_grant']).rjust(5) for r in rows if r['funder'] == s))
print('pct linked to any award record of the funder')
for s in ONLY: print(s.ljust(9), ' '.join(str(r['pct_linked_any_award']).rjust(5) for r in rows if r['funder'] == s))
