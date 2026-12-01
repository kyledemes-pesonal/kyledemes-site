"""The OpenAlex side of the coverage question: gold and hybrid articles (type:article) by publication year, by author country
(2015-2025), and by corresponding institution (2023). Saved files are reused unless --refresh is given (OpenAlex changes daily;
the published files were pulled on 29 Nov 2026).
Writes results/bases_by_year.csv, results/bases_by_country.csv, results/corresponding_institutions_2023.csv."""
import os, sys
from common import get, result, write_csv

BASE = 'type:article,oa_status:gold|hybrid'
refresh = '--refresh' in sys.argv
def need(name):
    if os.path.exists(result(name)) and not refresh:
        print('using saved', name, '(--refresh to pull again)')
        return False
    return True

if need('bases_by_year.csv'):
    rows = []
    for y in range(2010, 2026):
        g = {x['key_display_name']: x['count'] for x in get('works', {'filter': f'{BASE},publication_year:{y}', 'group_by': 'oa_status'})['group_by']}
        lf = {x['key_display_name']: x['count'] for x in get('works', {'filter': f'{BASE},publication_year:{y},apc_list.value_usd:>0', 'group_by': 'oa_status'})['group_by']}
        c = get('works', {'filter': f'{BASE},publication_year:{y},corresponding_institution_ids:!null', 'per_page': 1, 'select': 'id'})['meta']['count']
        rows.append({'year': y, 'gold': g.get('gold', 0), 'hybrid': g.get('hybrid', 0), 'gold_with_list_fee': lf.get('gold', 0),
                     'hybrid_with_list_fee': lf.get('hybrid', 0), 'with_corresponding_institution': c})
    write_csv(result('bases_by_year.csv'), rows)

if need('bases_by_country.csv'):
    rows = []
    for y in range(2015, 2026):
        g = get('works', {'filter': f'{BASE},publication_year:{y}', 'group_by': 'authorships.countries', 'per_page': 200})['group_by']
        rows += [{'year': y, 'country_code': x['key'].rsplit('/', 1)[-1], 'country': x['key_display_name'], 'articles': x['count']} for x in g]
    write_csv(result('bases_by_country.csv'), rows)   # the API returns the 200 largest countries a year

if need('corresponding_institutions_2023.csv'):
    rows, cursor = [], '*'
    while cursor:
        g = get('works', {'filter': f'{BASE},publication_year:2023', 'group_by': 'corresponding_institution_ids', 'per_page': 200, 'cursor': cursor})
        if not g['group_by']:
            break
        rows += [{'institution_id': x['key'].rsplit('/', 1)[-1], 'articles': x['count']} for x in g['group_by'] if x['key'] and x['key'] != 'unknown']
        cursor = g['meta'].get('next_cursor')
    write_csv(result('corresponding_institutions_2023.csv'), rows)
print('done')
