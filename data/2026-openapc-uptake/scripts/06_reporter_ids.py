"""OpenAPC institutions (institutions.csv, ROR IDs) to OpenAlex institution IDs. Writes results/reporter_ids.csv."""
from common import get, read_csv, result, write_csv

inst = read_csv('institutions.csv')
ror = lambda r: r['ror_id'].strip().rstrip('/').split('/')[-1] if r['ror_id'] not in ('', 'NA') else ''
rors = sorted({ror(r) for r in inst} - {''})
m = {}
for i in range(0, len(rors), 50):
    for x in get('institutions', {'filter': 'ror:' + '|'.join(rors[i:i + 50]), 'per_page': 100, 'select': 'id,ror,display_name,country_code'})['results']:
        m[(x['ror'] or '').rstrip('/').split('/')[-1]] = x
write_csv(result('reporter_ids.csv'), [{'institution': r['institution'], 'country': r['country'], 'ror': ror(r),
                                        'openalex_id': m[ror(r)]['id'].rsplit('/', 1)[-1] if ror(r) in m else ''} for r in inst])
print('institutions', len(inst), 'with ROR', len(rors), 'matched', len(m))
