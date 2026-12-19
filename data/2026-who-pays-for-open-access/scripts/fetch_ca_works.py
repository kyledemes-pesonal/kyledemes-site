"""Page every Canadian-authored article/review (authorships.countries:CA) for one publication year and keep a
compact record per work. Split into one cursor per primary_topic.domain.id (1,2,3,4,null) run in parallel threads.
Works with more than 100 authors (is_authors_truncated) are re-fetched singly so every authorship (and so every
corresponding-author flag) is seen.

Output: data/ca_works_<year>.jsonl   Run: python3 fetch_ca_works.py 2024 [2025]
"""
import json, os, sys, time, threading
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from oax import get

HERE = os.path.dirname(os.path.abspath(__file__))
SELECT = ('id,doi,publication_year,type,open_access,apc_list,apc_paid,primary_location,corresponding_institution_ids,'
          'authorships,primary_topic,is_authors_truncated,language')
sid = lambda x: x.rsplit('/', 1)[-1] if isinstance(x, str) else x


def compact(w):
    pl = w.get('primary_location') or {}
    ps = pl.get('source') or {}
    pt = w.get('primary_topic') or {}
    al, ap = w.get('apc_list') or {}, w.get('apc_paid') or {}
    oa = w.get('open_access') or {}
    countries, corr_countries, inst_cc = set(), set(), {}
    n_corr = 0
    for a in w.get('authorships') or []:
        cs = set(a.get('countries') or [])
        for i in a.get('institutions') or []:
            if i.get('country_code'):
                cs.add(i['country_code'])
                inst_cc[sid(i.get('id'))] = i['country_code']
        countries |= cs
        if a.get('is_corresponding'):
            n_corr += 1
            corr_countries |= cs
    corr_insts = [sid(x) for x in w.get('corresponding_institution_ids') or []]
    return {
        'id': sid(w['id']), 'doi': (w.get('doi') or '').replace('https://doi.org/', '') or None,
        'year': w.get('publication_year'), 'type': w.get('type'), 'lang': w.get('language'),
        'oa_status': oa.get('oa_status'), 'is_oa': oa.get('is_oa'), 'any_repo_ft': oa.get('any_repository_has_fulltext'),
        'apc_list_val': al.get('value'), 'apc_list_cur': al.get('currency'), 'apc_list_usd': al.get('value_usd'),
        'apc_list_prov': al.get('provenance'),
        'apc_paid_val': ap.get('value'), 'apc_paid_cur': ap.get('currency'), 'apc_paid_usd': ap.get('value_usd'),
        'apc_paid_prov': ap.get('provenance'),
        'src': sid(ps.get('id')), 'src_name': ps.get('display_name'), 'src_type': ps.get('type'),
        'src_is_oa': ps.get('is_oa'), 'src_doaj': ps.get('is_in_doaj'),
        'host': sid(ps.get('host_organization')), 'host_name': ps.get('host_organization_name'),
        'host_lineage': [sid(x) for x in ps.get('host_organization_lineage') or []],
        'host_lineage_names': ps.get('host_organization_lineage_names'),
        'pl_license': pl.get('license'), 'pl_version': pl.get('version'), 'pl_is_oa': pl.get('is_oa'),
        'domain': sid((pt.get('domain') or {}).get('id')), 'field': sid((pt.get('field') or {}).get('id')),
        'field_name': (pt.get('field') or {}).get('display_name'),
        'n_auth': len(w.get('authorships') or []), 'truncated': w.get('is_authors_truncated'),
        'countries': sorted(countries), 'n_corr_authorships': n_corr, 'corr_countries': sorted(corr_countries),
        'corr_insts': corr_insts, 'corr_inst_cc': {i: inst_cc.get(i) for i in corr_insts},
    }


def page(year, dom, fh, lock, prog):
    filt = f'type:article|review,authorships.countries:CA,publication_year:{year},primary_topic.domain.id:{dom}'
    cursor, n = '*', 0
    while cursor:
        r = get('works', filter=filt, per_page=200, cursor=cursor, select=SELECT)
        with lock:
            for w in r['results']:
                fh.write(json.dumps(compact(w)) + '\n')
        n += len(r['results'])
        prog[dom] = (n, r['meta']['count'])
        cursor = r['meta'].get('next_cursor')
        if not r['results']:
            break
    return dom, n


def refetch_truncated(path):
    recs = [json.loads(l) for l in open(path)]
    todo = [i for i, w in enumerate(recs) if w['truncated']]
    print(f'refetching {len(todo)} truncated works singly', flush=True)

    def one(i):
        w = get('works/' + recs[i]['id'], select=SELECT)
        return i, compact(w)
    with ThreadPoolExecutor(6) as ex:
        for k, (i, c) in enumerate(ex.map(one, todo)):
            c['refetched_single'] = True
            recs[i] = c
            if k % 250 == 0:
                print('  refetched', k, flush=True)
    with open(path, 'w') as fh:
        for w in recs:
            fh.write(json.dumps(w) + '\n')
    return len(todo)


def run(year):
    path = os.path.join(HERE, f'data/ca_works_{year}.jsonl')
    lock, prog, t0 = threading.Lock(), {}, time.time()
    with open(path, 'w') as fh, ThreadPoolExecutor(5) as ex:
        futs = [ex.submit(page, year, d, fh, lock, prog) for d in ('1', '2', '3', '4', 'null')]
        while not all(f.done() for f in futs):
            time.sleep(20)
            print(year, f'{time.time()-t0:.0f}s', {k: v for k, v in sorted(prog.items())}, flush=True)
        res = [f.result() for f in futs]
    print(year, 'paged', res, flush=True)
    refetch_truncated(path)
    print(year, 'done', f'{time.time()-t0:.0f}s', flush=True)


if __name__ == '__main__':
    for y in [int(a) for a in sys.argv[1:]] or [2024]:
        run(y)
