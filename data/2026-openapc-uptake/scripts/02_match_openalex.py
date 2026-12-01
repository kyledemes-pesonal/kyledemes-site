"""Look up every OpenAPC DOI (fee file and agreements file) in OpenAlex.
Pass 1: batches of 50 DOIs; a work is kept under the DOI OpenAlex returns. A batch the API rejects is split until the bad DOI
is isolated (and logged), so nothing is dropped silently. Resumable: DOIs already asked are skipped.
Pass 2: each DOI still not found is asked on its own. OpenAlex follows DOI merges (preprint to article, versions), so it may
return a work under another DOI; that work is kept as a 'merged' match only if its journal shares an ISSN with the OpenAPC row
and its publication year is within one year of OpenAPC's year.
Writes cache/openalex_match.jsonl and cache/openalex_merged.jsonl (article-level, not published) and results/match_summary.json."""
import concurrent.futures as cf, json, os, urllib.error
from common import cache, clean_doi, get, read_csv, result

SELECT = 'id,doi,publication_year,type,open_access,apc_list,apc_paid,primary_location,corresponding_institution_ids'
rows = {'fee': read_csv('apc_de.csv'), 'ta': read_csv('ta.csv')}
dois = sorted({clean_doi(r['doi']) for rs in rows.values() for r in rs} - {''})
OUT, MERGED, BAD = cache('openalex_match.jsonl'), cache('openalex_merged.jsonl'), cache('rejected_dois.json')

def slim(w):
    src = (w.get('primary_location') or {}).get('source') or {}
    return {'id': w['id'].rsplit('/', 1)[-1], 'doi': (w.get('doi') or '').replace('https://doi.org/', '').lower(),
            'year': w.get('publication_year'), 'type': w.get('type'), 'oa_status': (w.get('open_access') or {}).get('oa_status'),
            'apc_list': w.get('apc_list'), 'apc_paid': w.get('apc_paid'),
            'source_id': (src.get('id') or '').rsplit('/', 1)[-1] or None, 'source': src.get('display_name'),
            'issns': src.get('issn') or [], 'publisher': src.get('host_organization_name'),
            'corresponding_institution_ids': [i.rsplit('/', 1)[-1] for i in (w.get('corresponding_institution_ids') or [])]}

def fetch(batch):
    try:
        return batch, get('works', {'filter': 'doi:' + '|'.join(batch), 'select': SELECT, 'per_page': 100})['results'], []
    except urllib.error.HTTPError as e:
        if e.code != 400:
            raise
        if len(batch) == 1:
            return batch, [], batch
        h = len(batch) // 2
        a, b = fetch(batch[:h]), fetch(batch[h:])
        return batch, a[1] + b[1], a[2] + b[2]

done = set()
if os.path.exists(OUT):
    for l in open(OUT):
        done.update(json.loads(l).get('_asked', []))
todo = [d for d in dois if d not in done]
print('DOIs', len(dois), 'to ask', len(todo), flush=True)
bad = []
with open(OUT, 'a') as out, cf.ThreadPoolExecutor(12) as ex:
    for i, (batch, res, rejected) in enumerate(ex.map(fetch, [todo[i:i + 50] for i in range(0, len(todo), 50)])):
        for w in res:
            out.write(json.dumps(slim(w)) + '\n')
        out.write(json.dumps({'_asked': batch}) + '\n')
        bad += rejected
        if i % 500 == 0:
            print(i * 50, flush=True)
json.dump(bad, open(BAD, 'w'))

found = set()
for l in open(OUT):
    w = json.loads(l)
    if 'id' in w:
        found.add(w['doi'])
missing = [d for d in dois if d not in found]
issn_of, year_of = {}, {}
for rs in rows.values():
    for r in rs:
        d = clean_doi(r['doi'])
        issn_of.setdefault(d, set()).update(x for x in (r['issn'], r['issn_print'], r['issn_electronic'], r['issn_l']) if x not in ('', 'NA'))
        year_of[d] = int(r['period'])
asked2 = set()
if os.path.exists(MERGED):
    for l in open(MERGED):
        asked2.add(json.loads(l)['asked'])
def one(d):
    try:
        return d, get('works', {'filter': f'doi:{d}', 'select': SELECT, 'per_page': 5})['results']
    except urllib.error.HTTPError:
        return d, []
with open(MERGED, 'a') as out, cf.ThreadPoolExecutor(6) as ex:
    for d, res in ex.map(one, [d for d in missing if d not in asked2]):
        rec = {'asked': d, 'returned': len(res)}
        if len(res) == 1:
            w = slim(res[0])
            rec['accepted'] = bool(issn_of.get(d, set()) & set(w['issns'])) and w['year'] is not None and abs(w['year'] - year_of[d]) <= 1
            rec['work'] = w
        out.write(json.dumps(rec) + '\n')
merged = [json.loads(l) for l in open(MERGED)]
summary = {'dois': len(dois), 'found_same_doi': len(found & set(dois)), 'rejected_by_api': bad,
           'merged_asked': len(merged), 'merged_returned_one': sum(1 for m in merged if m['returned'] == 1),
           'merged_accepted': sum(1 for m in merged if m.get('accepted'))}
json.dump(summary, open(result('match_summary.json'), 'w'), indent=1)
print(json.dumps(summary, indent=1))
