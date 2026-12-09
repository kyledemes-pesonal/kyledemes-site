"""Is the web address stored in each sampled grant DOI still the grant's address, or does the page only work because
the funder's own website redirects the old address?
For every DOI in data/resolve_check.jsonl: ask the DOI system (doi.org handle API, type=URL) for the registered URL,
and compare it with the final URL reached in the resolution check. Ignores scheme, 'www.', letter case of the host,
a trailing slash and a trailing index page. Four workers, each pausing half a second between requests. Output: data/registered_urls.jsonl, then
results/registered_url_summary.csv (by outcome of the resolution check) and
results/registered_url_moved_by_registrant.csv."""
import json, os, re, time, csv, collections
from urllib.parse import urlparse, unquote
from common import http_get
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = f'{HERE}/data/registered_urls.jsonl'
def key(u):
    p = urlparse(unquote(u or '').strip()); host = (p.netloc or '').lower().removeprefix('www.')
    path = re.sub(r'/(index\.(html?|php|aspx?))?$', '', p.path or '')
    return host + path + (('?' + p.query) if p.query else '')
rows = {json.loads(l)['doi']: json.loads(l) for l in open(f'{HERE}/data/resolve_check.jsonl')}
done = {}
if os.path.exists(OUT):
    for l in open(OUT): d = json.loads(l); done[d['doi']] = d
import threading
from concurrent.futures import ThreadPoolExecutor
lock = threading.Lock(); local = threading.local()
def fetch(doi):
    if not hasattr(local, 's'):
        local.s = True
    d = dict(doi=doi)
    try:
        r = http_get(f'https://doi.org/api/handles/{doi}', params={'type': 'URL'}, timeout=30).json()
        d['responseCode'] = r.get('responseCode')
        d['registered_url'] = next((v['data']['value'] for v in r.get('values') or [] if v.get('type') == 'URL'), None)
    except Exception as e:
        d['error'] = type(e).__name__
    time.sleep(0.5)
    return d
with open(OUT, 'a') as fh, ThreadPoolExecutor(4) as ex:   # 4 workers, each pausing 0.5 s: at most a few requests a second
    for d in ex.map(fetch, [doi for doi in rows if doi not in done]):
        with lock: fh.write(json.dumps(d) + '\n'); fh.flush(); done[d['doi']] = d
# same rule as outcome() in resolve_summary.py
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
def kind(ru, fu):
    a, b = key(ru), key(fu)
    if a == b or a.lower() == b.lower(): return 'same'                      # identical, or differs only in letter case
    if 'PublicAwardRedirect' in ru: return 'redirect_service'               # proposalCENTRAL: address built to redirect
    return 'moved'                                                           # the site moved or was restructured
c = collections.Counter(); moved = collections.Counter(); ex = {}
for doi, r in rows.items():
    d = done.get(doi) or {}; o = outcome(r)
    if not d.get('registered_url') or not r.get('final_url'): c[(o, 'unknown')] += 1; continue
    m = kind(d['registered_url'], r['final_url']); c[(o, m)] += 1
    if m == 'moved':
        k = (r['registrant'], r.get('publisher'), o); moved[k] += 1; ex.setdefault(k, (d['registered_url'], r['final_url']))
with open(f'{HERE}/results/registered_url_summary.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['outcome', 'registered_url_vs_final', 'dois'])
    for (o, m), n in sorted(c.items()): w.writerow([o, m, n])
with open(f'{HERE}/results/registered_url_moved_by_registrant.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['registrant', 'publisher', 'outcome', 'dois', 'example_registered_url', 'example_final_url'])
    for k, n in moved.most_common(): w.writerow([*k, n, *ex[k]])
for (o, m), n in sorted(c.items()): print(f'{o:14s} {m:18s} {n}')
print('\nStored address out of date (registrant, publisher, outcome): DOIs')
for k, n in moved.most_common(): print(' ', k, n)
