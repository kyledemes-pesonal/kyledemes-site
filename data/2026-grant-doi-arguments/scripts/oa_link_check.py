"""Does OpenAlex link a paper to the grant its acknowledgement cites? For sampled papers (data/oa_tei_sample.jsonl,
funder platforms excluded) we take each grant cited in the acknowledgement, as a registered grant DOI or as a grant
number, and check the paper's OpenAlex awards (singleton work lookups, free):
  real      the funder's own grant record (registry or grant-DOI record) for that grant is linked
  minted    only an award minted from the paper's funding note whose id is that DOI/number string is linked
  missing   neither
Output: results/oa_link_check.csv (per funder, cite type, period).
Run on 7 Dec 2026, and again on 8 Dec after OpenAlex changed how it matches cited DOIs, as
`oa_link_check.py 20261208` (same saved sample and grant lists; writes results/oa_link_check_20261208.csv)."""
import sys, os, json, gzip, csv, collections
sys.path.insert(0, os.path.dirname(__file__))
from common import FUNDERS, HERE, oa
from match import norm
from concurrent.futures import ThreadPoolExecutor
TAG = '_' + sys.argv[1] if len(sys.argv) > 1 else ''
rows = [json.loads(l) for l in open(f'{HERE}/data/oa_tei_sample.jsonl')]
rows = [r for r in rows if not r.get('missing') and not r['platform'] and (r['doi_reg'] or r['ids_near'])]
REG_BY_DOI, REG_BY_NUM, REG_IDS = {}, {}, {}
for s in {r['funder'] for r in rows}:
    p = f'{HERE}/data/registry_ids/{s}.json.gz'
    bd, bn = collections.defaultdict(set), collections.defaultdict(set)
    regs = json.load(gzip.open(p, 'rt'))['registry'] if os.path.exists(p) else []
    for a in regs:
        gid = a['id'].split('/')[-1]
        if a.get('doi'): bd[a['doi'].lower().replace('https://doi.org/', '')].add(gid)
        for x in [a.get('funder_award_id') or ''] + (a.get('alternate_funder_award_ids') or []):
            if x: bn[norm(x)].add(gid)
    REG_BY_DOI[s], REG_BY_NUM[s], REG_IDS[s] = bd, bn, {a['id'].split('/')[-1] for a in regs}
def awards(w):
    r = oa(f'works/{w}?select=id,awards')
    return (r or {}).get('awards') or []
with ThreadPoolExecutor(8) as ex: AW = dict(zip([r['work'] for r in rows], ex.map(awards, [r['work'] for r in rows])))
def classify(s, aw, cited_norm, real_ids):
    linked = {a['id'].split('/')[-1] for a in aw}
    if linked & real_ids: return 'real'
    for a in aw:
        if a['id'].split('/')[-1] in REG_IDS[s]: continue
        if cited_norm and cited_norm in norm(a.get('funder_award_id') or ''): return 'minted'
    return 'missing'
tally = collections.defaultdict(collections.Counter); examples = collections.defaultdict(list)
for r in rows:
    s = r['funder']; aw = AW[r['work']]; per = 'pre-2025' if r['year'] < 2025 else '2025-26'
    for d in r['doi_reg']:
        real = REG_BY_DOI[s].get(d, set()) | REG_BY_NUM[s].get(norm(d.split('/', 1)[1]), set())   # grant record by DOI, or by the number the DOI spells
        c = classify(s, aw, norm(d), real); tally[(s, 'doi', per)][c] += 1
        if c != 'real' and len(examples[(s, c)]) < 3: examples[(s, c)].append((r['work'], d))
    if not r['doi_reg']:          # number-only papers, as a baseline
        for n in r['ids_near']:
            real = REG_BY_NUM[s].get(n, set())
            if not real: continue
            tally[(s, 'number_only', per)][classify(s, aw, n, real)] += 1
out = []
for (s, kind, per), c in sorted(tally.items()):
    n = sum(c.values())
    out.append(dict(funder=s, cited_as=kind, period=per, citations=n, pct_real=round(100 * c['real'] / n, 1),
                    pct_minted_only=round(100 * c['minted'] / n, 1), pct_missing=round(100 * c['missing'] / n, 1)))
with open(f'{HERE}/results/oa_link_check{TAG}.csv', 'w', newline='') as fh:
    wr = csv.DictWriter(fh, fieldnames=list(out[0])); wr.writeheader(); wr.writerows(out)
for o in out: print(o)
for k, v in sorted(examples.items()): print(k, v)
