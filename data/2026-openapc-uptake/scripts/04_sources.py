"""List-price fields for every journal (source) the OpenAPC articles sit in: apc_prices (latest), apc_usd and apc_usd_by_year
(year-by-year prices, which OpenAlex holds from 2019). Resumable. Writes cache/sources_apc.jsonl."""
import json, os
from common import cache, get

ids = set()
for fn in ('openalex_match.jsonl', 'openalex_merged.jsonl'):
    for l in open(cache(fn)):
        w = json.loads(l); w = w.get('work', w)
        if w.get('source_id'):
            ids.add(w['source_id'])
OUT = cache('sources_apc.jsonl')
have = set()
if os.path.exists(OUT):
    have = {json.loads(l)['id'].rsplit('/', 1)[-1] for l in open(OUT)}
todo = sorted(ids - have)
print('sources', len(ids), 'to fetch', len(todo))
with open(OUT, 'a') as out:
    for i in range(0, len(todo), 50):
        res = get('sources', {'filter': 'openalex:' + '|'.join(todo[i:i + 50]), 'per_page': 100,
                              'select': 'id,display_name,host_organization_name,is_oa,is_in_doaj,apc_prices,apc_usd,apc_usd_by_year'})['results']
        for s in res:
            out.write(json.dumps(s) + '\n')
print('done')
