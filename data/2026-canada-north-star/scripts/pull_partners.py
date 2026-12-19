# Pillar 1: who Canada co-authors with, by year (articles, whole counting)
import json
from oa import count, group
from defs import ART, REGIONS
out = {}
for y in range(2010, 2026):
    base = f'{ART},publication_year:{y},institutions.country_code:CA'
    row = {'total': count(base), 'intl': count(base + ',countries_distinct_count:>1')}
    for key, _, codes in REGIONS:
        row[key] = count(base + ',institutions.country_code:' + '|'.join(codes))
    row['by_country'] = {g['key'].split('/')[-1]: g['count'] for g in group(base, 'institutions.country_code')}
    out[y] = row
    print(y, row['total'], row['intl'], {k: row[k] for k, _, _ in REGIONS})
json.dump(out, open('../results/partners.json', 'w'), indent=1)
