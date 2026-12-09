"""Persistence check: do registered grant DOIs resolve to a working page about the grant?
Random sample (seed 42) of up to N grant DOIs per registrant (Crossref member / DataCite client) from the 4 Dec 2026
full downloads of every Crossref grant record and DataCite award record. For each DOI: GET https://doi.org/<doi>,
follow redirects, record doi.org's answer, the final URL and status, and whether the page text carries the grant's
award number or title. One request per second per host. Output: data/resolve_check.jsonl (appends; skips done DOIs)."""
import gzip, json, os, random, re, sys, time, threading, collections, html
from urllib.parse import urlparse
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import http_get, RAW
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = f'{HERE}/data/resolve_check.jsonl'
N = int(os.environ.get('N', 40)); UA = 'grant-doi-resolution-check/0.1 (research; one request per second per host)'
TEST = {'7822', '0'}  # Crossref test accounts
def norm(s): return re.sub(r'[^a-z0-9]', '', (s or '').lower())
def load():
    groups = collections.defaultdict(list)
    with gzip.open(f'{RAW}/crossref_grants_full.jsonl.gz', 'rt') as f:
        for l in f:
            r = json.loads(l)
            if r.get('member') in TEST or r['DOI'].startswith('10.5555/') or r['DOI'].startswith('10.32013/'): continue
            p = (r.get('project') or [{}])[0]
            title = ((p.get('project-title') or [{}])[0]).get('title')
            groups[('crossref', r.get('member'), r.get('publisher'))].append((r['DOI'].lower(), r.get('award'), title))
    with gzip.open(f'{RAW}/datacite_awards_full.jsonl.gz', 'rt') as f:
        for l in f:
            r = json.loads(l); a = r['attributes']
            client = (((r.get('relationships') or {}).get('client') or {}).get('data') or {}).get('id') or (a.get('publisher') or {}).get('name')
            if client and 'test' in client.lower(): continue
            award = next((i.get('identifier') for i in a.get('identifiers') or [] if i.get('identifier')), None)
            title = ((a.get('titles') or [{}])[0]).get('title')
            groups[('datacite', client, (a.get('publisher') or {}).get('name'))].append((a['doi'].lower(), award, title))
    return groups
host_lock = collections.defaultdict(threading.Lock); host_last = collections.defaultdict(float)
def polite(host):
    with host_lock[host]:
        wait = host_last[host] + (0.34 if host == 'doi.org' else 1.0) - time.time()   # doi.org: 3/s; funder sites: 1/s
        if wait > 0: time.sleep(wait)
        host_last[host] = time.time()
class Hook:
    def __init__(self): pass
    def get(self, url):
        hops = []
        for _ in range(12):
            polite(urlparse(url).netloc)
            r = http_get(url, headers={'User-Agent': UA}, timeout=30, follow=False)
            hops.append((url, r.status_code))
            if r.is_redirect or r.status_code in (301, 302, 303, 307, 308):
                nxt = r.headers.get('Location')
                if not nxt: break
                url = urljoin(url, nxt); continue
            return hops, r
        return hops, None
def check(item, src, reg, pub, n_reg):
    doi, award, title = item
    row = dict(doi=doi, source=src, registrant=reg, publisher=pub, registrant_dois=n_reg, award=award, title=(title or '')[:200])
    try:
        hops, r = Hook().get('https://doi.org/' + doi)
        row['doi_org_status'] = hops[0][1]; row['hops'] = len(hops)
        row['final_url'] = hops[-1][0]; row['final_status'] = hops[-1][1]
        if r is not None and r.status_code == 200:
            t = r.text[:2_000_000]
            tt = re.search(r'<title[^>]*>(.*?)</title>', t, re.S | re.I)
            row['page_title'] = html.unescape(re.sub(r'\s+', ' ', tt.group(1)).strip())[:200] if tt else None
            txt = norm(html.unescape(re.sub(r'<[^>]+>', ' ', t)))
            row['page_has_award'] = bool(award and len(norm(award)) >= 3 and norm(award) in txt)
            row['page_has_title'] = bool(title and len(norm(title)) >= 12 and norm(title)[:40] in txt)
            row['soft_404'] = bool(re.search(r'not found|404|page introuvable|nicht gefunden|no longer available|does not exist|error', row['page_title'] or '', re.I))
    except Exception as e:
        row['error'] = type(e).__name__ + ': ' + str(e)[:200]
    return row
if __name__ == '__main__':
    groups = load()
    done = set()
    if os.path.exists(OUT):
        for l in open(OUT): done.add(json.loads(l)['doi'])
    jobs = []
    for (src, reg, pub), items in groups.items():
        rnd = random.Random(42); items = sorted(set(items)); rnd.shuffle(items)
        for it in items[:N]:
            if it[0] not in done: jobs.append((it, src, reg, pub, len(items)))
    random.Random(7).shuffle(jobs)   # interleave registrants so different hosts run in parallel
    print(len(groups), 'registrants;', len(jobs), 'DOIs to check', flush=True)
    lock = threading.Lock(); k = 0
    with open(OUT, 'a') as fh, ThreadPoolExecutor(12) as ex:
        for row in ex.map(lambda j: check(*j), jobs):
            with lock:
                fh.write(json.dumps(row) + '\n'); fh.flush(); k += 1
                if k % 200 == 0: print(k, flush=True)
    print('DONE', flush=True)
