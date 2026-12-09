"""Persistence: grant DOIs against the random Crossref DOIs, counted the same way. Uses resolve_summary.py's outcome rules,
then two bases: dead among the DOIs whose site answered (as in resolve_summary.csv), and dead pages (404 or 410 only,
leaving out server errors, which may be temporary) among all DOIs that got an answer, counting sites that blocked the
check as working. Publishers' sites blocked far more of the Crossref sample than funders' sites did, so only the second
base compares like with like. Reads data/resolve_check.jsonl and data/crossref_resolve_check.jsonl.
Output: results/persistence_like_for_like.csv"""
import sys, os, re, json, csv, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE
def outcome(r):   # the same rules as resolve_summary.py
    if r.get('doi_org_status') == 404: return 'doi_not_found'
    if r.get('error') or r.get('final_status') is None: return 'error'
    fs = r['final_status']
    if fs in (202, 401, 403, 429): return 'refused'
    if fs in (404, 410) or fs >= 500: return 'broken'
    if fs == 200:
        if re.search(r'/404\b|error-404', r.get('final_url') or ''): return 'broken'
        if r.get('soft_404') and not (r.get('page_has_award') or r.get('page_has_title')): return 'broken'
        return 'works_grant' if (r.get('page_has_award') or r.get('page_has_title')) else 'works_other'
    return 'error'
out = []
for name, label in (('resolve_check', 'grant DOIs'), ('crossref_resolve_check', 'Crossref DOIs')):
    rows = [json.loads(l) for l in open(f'{HERE}/data/{name}.jsonl')]
    sets = [('all years', rows)]
    if name == 'crossref_resolve_check': sets.append(('2019 on', [r for r in rows if (r.get('year') or 0) >= 2019]))
    for years, sel in sets:
        c = collections.Counter(outcome(r) for r in sel); n = len(sel)
        dead = [r for r in sel if outcome(r) in ('broken', 'doi_not_found')]
        dead_4xx = [r for r in dead if (r.get('final_status') or 0) < 500]
        answered = n - c['refused'] - c['error']; with_answer = n - c['error']
        out.append(dict(sample=label, years=years, dois=n, refused=c['refused'], pct_refused=round(100 * c['refused'] / n, 1),
                        dead=len(dead), dead_server_error=len(dead) - len(dead_4xx),
                        pct_dead_of_answered=round(100 * len(dead) / answered, 2),
                        pct_dead_404_410_blocked_counted_working=round(100 * len(dead_4xx) / with_answer, 2)))
with open(f'{HERE}/results/persistence_like_for_like.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
for o in out: print(o)
