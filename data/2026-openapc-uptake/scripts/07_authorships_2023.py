"""Author countries and corresponding institutions for every 2023 gold or hybrid article in OpenAPC (needed to line up who
reported an article with who wrote it). Resumable. Writes cache/authorships_2023.jsonl (article-level, not published)."""
import concurrent.futures as cf, json, os
from common import cache, get

ids = set()
for fn, key in (('openalex_match.jsonl', None), ('openalex_merged.jsonl', 'work')):
    for l in open(cache(fn)):
        w = json.loads(l)
        if key:
            if not w.get('accepted'):
                continue
            w = w[key]
        if w.get('year') == 2023 and w.get('type') == 'article' and w.get('oa_status') in ('gold', 'hybrid'):
            ids.add(w['id'])
OUT = cache('authorships_2023.jsonl')
have = set()
if os.path.exists(OUT):
    have = {json.loads(l)['id'] for l in open(OUT)}
todo = sorted(ids - have)
print('works', len(ids), 'to fetch', len(todo), flush=True)
def fetch(batch):
    return get('works', {'filter': 'openalex:' + '|'.join(batch), 'per_page': 100, 'select': 'id,authorships,corresponding_institution_ids'})['results']
with open(OUT, 'a') as out, cf.ThreadPoolExecutor(6) as ex:
    for i, res in enumerate(ex.map(fetch, [todo[i:i + 50] for i in range(0, len(todo), 50)])):
        for w in res:
            out.write(json.dumps({'id': w['id'].rsplit('/', 1)[-1],
                                  'countries': sorted({c for a in w.get('authorships') or [] for c in (a.get('countries') or [])}),
                                  'corresponding_institution_ids': [x.rsplit('/', 1)[-1] for x in (w.get('corresponding_institution_ids') or [])]}) + '\n')
        if i % 200 == 0:
            print(i * 50, flush=True)
print('done')
