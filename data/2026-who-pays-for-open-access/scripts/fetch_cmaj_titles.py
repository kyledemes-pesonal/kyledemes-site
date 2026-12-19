"""Titles of CMAJ (S4362743) gold/hybrid works in ca_works_<year>.jsonl, so analyze.py can price only CMAJ's
research papers. OpenAlex puts CMAJ's APC on every item, but CMAJ charges it on research papers only; the rest are
commentaries, practice pieces, essays and French translations stored as separate records.
Output: data/cmaj_titles_<year>.json {work id: title}.   Run: python3 fetch_cmaj_titles.py 2024"""
import sys, json, os
from oax import get
HERE = os.path.dirname(os.path.abspath(__file__))
for y in sys.argv[1:] or ['2024']:
    ids = [w['id'] for w in map(json.loads, open(os.path.join(HERE, f'data/ca_works_{y}.jsonl')))
           if w['src'] == 'S4362743' and w['oa_status'] in ('gold', 'hybrid')]
    out = {}
    for k in range(0, len(ids), 50):
        r = get('works', filter='openalex:' + '|'.join(ids[k:k + 50]), per_page=50, select='id,display_name')
        out.update({x['id'].split('/')[-1]: x['display_name'] for x in r['results']})
    json.dump(out, open(os.path.join(HERE, f'data/cmaj_titles_{y}.json'), 'w'), indent=1, ensure_ascii=False)
    print(y, len(ids), 'CMAJ gold/hybrid works,', len(out), 'titles')
