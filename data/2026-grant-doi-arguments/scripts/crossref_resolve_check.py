"""Baseline for the persistence check: the same resolution test run on a random sample of Crossref DOIs in general.
Sample: OpenAlex works with a Crossref DOI (filter indexed_in:crossref,has_doi:true; sample=N, seed=42), drawn 8 Dec 2026.
Each DOI is followed from doi.org exactly as in resolve_check.py (doi.org 3/s, any other host 1/s), and the page counts
as showing the work if its text carries the work's title. Output: data/crossref_resolve_check.jsonl."""
import os, sys, json, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from resolve_check import check, HERE
from concurrent.futures import ThreadPoolExecutor
from common import KEY, http_get
N = int(os.environ.get('N', 1500)); OUT = f'{HERE}/data/crossref_resolve_check.jsonl'
def sample():
    out, page = [], 1
    while len(out) < N:
        r = http_get('https://api.openalex.org/works', params={
            'filter': 'indexed_in:crossref,has_doi:true', 'sample': N, 'seed': 42, 'per_page': 200, 'page': page,
            'select': 'doi,title,publication_year,type,primary_location', **({'api_key': KEY} if KEY else {})}, timeout=60).json()
        res = r.get('results') or []
        if not res: break
        for w in res:
            pub = (((w.get('primary_location') or {}).get('source') or {}).get('host_organization_name'))
            out.append(((w['doi'] or '').replace('https://doi.org/', '').lower(), None, w.get('title'), w.get('publication_year'), w.get('type'), pub))
        page += 1
    return out[:N]
if __name__ == '__main__':
    items = sample(); print(len(items), 'DOIs', flush=True)
    done = set()
    if os.path.exists(OUT):
        for l in open(OUT): done.add(json.loads(l)['doi'])
    jobs = [i for i in items if i[0] and i[0] not in done]
    lock = threading.Lock(); k = 0
    def run(i):
        doi, award, title, year, typ, pub = i
        row = check((doi, award, title), 'crossref_works', pub or 'unknown', pub, None)
        row['year'] = year; row['type'] = typ
        return row
    with open(OUT, 'a') as fh, ThreadPoolExecutor(16) as ex:
        for row in ex.map(run, jobs):
            with lock:
                fh.write(json.dumps(row) + '\n'); fh.flush(); k += 1
                if k % 100 == 0: print(k, flush=True)
    print('DONE', flush=True)
