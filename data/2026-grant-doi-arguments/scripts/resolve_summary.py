"""Summarise data/resolve_check.jsonl: does each sampled grant DOI resolve to a working page about the grant?
Outcome per DOI (first match wins):
  doi_not_found   doi.org itself answers 404 (the DOI isn't registered, or the handle is gone)
  error           no answer (timeout, connection or TLS failure, redirect loop)
  refused         the landing site answered 401/403/429, or 202 with a bot challenge: it blocked an automated check,
                  so the page's state is unknown
  broken          the landing page answered 404/410 or 5xx, redirected to the site's 404 page, or a 200 page whose title
                  says not found / error
  works_grant     200, and the page text carries the grant's award number or the start of its title
  works_other     200, but neither the award number nor the title is in the page text (a search page, a homepage,
                  or a page drawn by JavaScript)
Shares are reported over all DOIs and over DOIs that got an answer (refused and error left out), by registrant and
weighted by each registrant's DOI count (sample share x registrant DOIs).
Output: results/resolve_by_registrant.csv, results/resolve_summary.csv"""
import json, os, re, csv, collections
from urllib.parse import urlparse
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = [json.loads(l) for l in open(f'{HERE}/data/resolve_check.jsonl')]
def outcome(r):
    if r.get('doi_org_status') == 404: return 'doi_not_found'
    if r.get('error') or r.get('final_status') is None: return 'error'
    fs = r['final_status']
    if fs in (202, 401, 403, 429): return 'refused'   # 202 = a bot challenge page (AWS WAF and similar)
    if fs in (404, 410) or fs >= 500: return 'broken'
    if fs == 200:
        if re.search(r'/404\b|error-404', r.get('final_url') or ''): return 'broken'   # redirected to the site's 404 page
        if r.get('soft_404') and not (r.get('page_has_award') or r.get('page_has_title')): return 'broken'
        return 'works_grant' if (r.get('page_has_award') or r.get('page_has_title')) else 'works_other'
    return 'error'
OUTS = ['works_grant', 'works_other', 'broken', 'doi_not_found', 'refused', 'error']
by = collections.defaultdict(lambda: collections.Counter()); meta = {}; hosts = collections.defaultdict(collections.Counter)
for r in rows:
    k = (r['source'], r['registrant']); o = outcome(r); r['outcome'] = o
    by[k][o] += 1; meta[k] = (r.get('publisher'), r['registrant_dois'])
    if r.get('final_url'): hosts[k][urlparse(r['final_url']).netloc] += 1
os.makedirs(f'{HERE}/results', exist_ok=True)
with open(f'{HERE}/results/resolve_by_registrant.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['source', 'registrant', 'publisher', 'registrant_dois', 'sampled'] + OUTS + ['pct_broken_or_missing_of_answered', 'main_landing_host'])
    for k in sorted(by, key=lambda k: -meta[k][1]):
        c = by[k]; n = sum(c.values()); ans = n - c['refused'] - c['error']
        bad = c['broken'] + c['doi_not_found']
        w.writerow([*k, *meta[k], n] + [c[o] for o in OUTS] + [round(100 * bad / ans, 1) if ans else None, hosts[k].most_common(1)[0][0] if hosts[k] else None])
tot = collections.Counter(); wt = collections.Counter(); regs_bad = 0; regs_ans = 0
for k, c in by.items():
    n = sum(c.values()); tot.update(c)
    for o in OUTS: wt[o] += c[o] / n * meta[k][1]
    ans = n - c['refused'] - c['error']
    if ans: regs_ans += 1; regs_bad += (c['broken'] + c['doi_not_found'] > 0)
N = sum(tot.values()); W = sum(wt.values())
ansN = N - tot['refused'] - tot['error']; ansW = W - wt['refused'] - wt['error']
with open(f'{HERE}/results/resolve_summary.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['outcome', 'sampled_dois', 'pct_of_sampled', 'pct_of_answered', 'weighted_dois', 'pct_weighted', 'pct_weighted_of_answered'])
    for o in OUTS:
        w.writerow([o, tot[o], round(100 * tot[o] / N, 1), round(100 * tot[o] / ansN, 1) if o not in ('refused', 'error') else None,
                    round(wt[o]), round(100 * wt[o] / W, 1), round(100 * wt[o] / ansW, 1) if o not in ('refused', 'error') else None])
print(f'{N} DOIs from {len(by)} registrants ({sum(m[1] for m in meta.values()):,} DOIs they hold); answered {ansN}')
for o in OUTS: print(f'  {o:14s} {tot[o]:5d}  {100*tot[o]/N:5.1f}%   weighted {100*wt[o]/W:5.1f}%')
print(f'registrants with an answer: {regs_ans}; with at least one broken or missing DOI: {regs_bad}')
