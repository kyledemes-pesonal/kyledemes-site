"""Page all works matching a filter into data/<name>.jsonl using the same compact record as fetch_ca_works.py
(truncated-author works re-fetched singly).
Run: python3 fetch_by_filter.py <name> '<filter>'
Used for:
  ca_sources_2024  type:article|review,publication_year:2024,primary_location.source.country_code:CA   (any author country)
  ca_sources_2025  type:article|review,publication_year:2025,primary_location.source.country_code:CA
  csp_2024         type:article|review,publication_year:2024,primary_location.source.publisher_lineage:P4310312929
  csp_2025         type:article|review,publication_year:2025,primary_location.source.publisher_lineage:P4310312929
  erudit_2024      type:article|review,publication_year:2024,doi_starts_with:10.7202
"""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from oax import get
from fetch_ca_works import SELECT, compact, refetch_truncated
HERE = os.path.dirname(os.path.abspath(__file__))
name, filt = sys.argv[1], sys.argv[2]
path = os.path.join(HERE, f'data/{name}.jsonl')
cursor, n, t0 = '*', 0, time.time()
with open(path, 'w') as fh:
    while cursor:
        r = get('works', filter=filt, per_page=200, cursor=cursor, select=SELECT)
        for w in r['results']:
            fh.write(json.dumps(compact(w)) + '\n')
        n += len(r['results'])
        cursor = r['meta'].get('next_cursor')
        if not r['results']:
            break
print(name, 'paged', n, 'of', r['meta']['count'], f'{time.time()-t0:.0f}s', flush=True)
refetch_truncated(path)
json.dump({'name': name, 'filter': filt, 'n': n, 'api_count': r['meta']['count']},
          open(os.path.join(HERE, f'data/{name}.meta.json'), 'w'))
