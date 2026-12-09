"""Uniqueness check. Grant numbers of 19 grant-DOI funders, from OpenAlex awards that come from each funder's own data
or grant-DOI records (registry provenance; downloaded for the 7 Dec study). (1) Across funders: how many of a funder's
normalised grant numbers are also another funder's grant number. (2) Within a funder: how many of its numbers name
more than one grant record. Output: results/collisions_by_funder.csv"""
import gzip, json, os, re, collections, csv
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REG = f'{HERE}/data/registry_ids'   # from registry_ids.py
def norm(s): return re.sub(r'[^A-Z0-9]', '', (s or '').upper())
ids = {}; recs = {}
for f in sorted(os.listdir(REG)):
    s = f.split('.')[0]; d = json.load(gzip.open(f'{REG}/{f}', 'rt'))['registry']
    c = collections.defaultdict(set)
    for a in d:
        n = norm(a.get('funder_award_id'))
        if len(n) >= 3: c[n].add(a['id'])
    ids[s] = c
owner = collections.defaultdict(set)
for s, c in ids.items():
    for n in c: owner[n].add(s)
out = []
for s, c in ids.items():
    n = len(c); shared = [k for k in c if len(owner[k]) > 1]
    with_other = collections.Counter(o for k in shared for o in owner[k] if o != s)
    multi = [k for k in c if len(c[k]) > 1]
    out.append(dict(funder=s, numbers=n, shared_with_other_funder=len(shared), pct_shared=round(100 * len(shared) / n, 1) if n else None,
                    top_other=', '.join(f'{o} {v}' for o, v in with_other.most_common(3)), example_shared=', '.join(shared[:3]),
                    numbers_naming_2plus_records=len(multi), pct_multi=round(100 * len(multi) / n, 2) if n else None, example_multi=', '.join(multi[:3])))
out.sort(key=lambda x: -x['numbers'])
with open(f'{HERE}/results/collisions_by_funder.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
for o in out: print(o)
