"""Download slim records for every Canadian-coauthored article or review, one JSONL per publication year.
Filter: authorships.countries:ca, type:article|review. Fields kept: work id, doi, year, date, type, source + publisher,
location licence/version, OA status, APC list/paid, corresponding author and institution ids, distinct country and
institution counts. Usage: python fetch_ca_works.py 2014 2026"""
import sys, json, os
from concurrent.futures import ThreadPoolExecutor
from oa import get
SEL = ('id,doi,publication_year,publication_date,type,primary_location,open_access,apc_paid,apc_list,'
       'corresponding_institution_ids,corresponding_author_ids,countries_distinct_count,institutions_distinct_count,language')
OUT = os.path.join(os.path.dirname(__file__), '..', 'works')
os.makedirs(OUT, exist_ok=True)
def slim(w):
    pl = w.get('primary_location') or {}
    s = pl.get('source') or {}
    oa = w.get('open_access') or {}
    return {'id': w['id'].rsplit('/', 1)[-1], 'doi': w.get('doi'), 'y': w.get('publication_year'),
            'date': w.get('publication_date'), 'type': w.get('type'), 'lang': w.get('language'),
            'src': (s.get('id') or '').rsplit('/', 1)[-1] or None, 'src_name': s.get('display_name'),
            'issn_l': s.get('issn_l'), 'src_type': s.get('type'), 'src_is_oa': s.get('is_oa'),
            'src_doaj': s.get('is_in_doaj'),
            'pub': (s.get('host_organization') or '').rsplit('/', 1)[-1] or None,
            'pub_name': s.get('host_organization_name'),
            'pub_lineage': [p.rsplit('/', 1)[-1] for p in (s.get('host_organization_lineage') or [])],
            'loc_license': pl.get('license'), 'loc_version': pl.get('version'), 'loc_is_oa': pl.get('is_oa'),
            'oa_status': oa.get('oa_status'), 'is_oa': oa.get('is_oa'),
            'apc_list': (w.get('apc_list') or {}).get('value_usd'), 'apc_paid': (w.get('apc_paid') or {}).get('value_usd'),
            'corr_inst': [i.rsplit('/', 1)[-1] for i in (w.get('corresponding_institution_ids') or [])],
            'corr_auth_n': len(w.get('corresponding_author_ids') or []),
            'n_countries': w.get('countries_distinct_count'), 'n_inst': w.get('institutions_distinct_count')}
def year(y):
    path = os.path.join(OUT, f'works_ca_{y}.jsonl')
    if os.path.exists(path + '.done'):
        return y, 'skip'
    n = 0; cur = '*'
    with open(path, 'w') as f:
        while cur:
            r = get('works', filter=f'authorships.countries:ca,type:article|review,publication_year:{y}',
                    select=SEL, per_page=200, cursor=cur)
            for w in r['results']:
                f.write(json.dumps(slim(w)) + '\n'); n += 1
            cur = r['meta'].get('next_cursor')
            if not r['results']: break
    open(path + '.done', 'w').write(str(n))
    return y, n
if __name__ == '__main__':
    a, b = int(sys.argv[1]), int(sys.argv[2])
    with ThreadPoolExecutor(13) as ex:
        for y, n in ex.map(year, range(a, b + 1)):
            print(y, n, flush=True)
