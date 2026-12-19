"""All OpenAlex sources with country_code:CA (any type), full records trimmed to the fields used.
Output: data/ca_sources.json   Run: python3 fetch_ca_sources.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from oax import get, url
HERE = os.path.dirname(os.path.abspath(__file__))
KEEP = ['id', 'display_name', 'issn_l', 'issn', 'type', 'country_code', 'host_organization', 'host_organization_name',
        'host_organization_lineage', 'is_oa', 'is_in_doaj', 'is_core', 'apc_usd', 'apc_prices', 'works_count',
        'counts_by_year', 'homepage_url', 'societies', 'is_in_scielo', 'is_ojs', 'oa_flip_year', 'first_publication_year',
        'last_publication_year', 'is_high_oa_rate', 'alternate_titles']
out, cursor = [], '*'
by_type = get('sources', filter='country_code:CA', group_by='type')
while cursor:
    r = get('sources', filter='country_code:CA', per_page=200, cursor=cursor)
    for s in r['results']:
        d = {k: s.get(k) for k in KEEP if k in s}
        d['id'] = d['id'].rsplit('/', 1)[-1]
        d['host_organization'] = (d.get('host_organization') or '').rsplit('/', 1)[-1] or None
        d['host_organization_lineage'] = [x.rsplit('/', 1)[-1] for x in d.get('host_organization_lineage') or []]
        d['counts_by_year'] = [c for c in d.get('counts_by_year') or [] if c['year'] in (2024, 2025)]
        out.append(d)
    cursor = r['meta'].get('next_cursor')
    if not r['results']:
        break
print('sources with country_code:CA', len(out), 'API count', r['meta']['count'])
print('present keys', sorted({k for s in out for k in s}))
json.dump({'filter': 'country_code:CA', 'url': url('sources', filter='country_code:CA'),
           'by_type': [(x['key'], x['count']) for x in by_type['group_by']], 'n': len(out), 'sources': out},
          open(os.path.join(HERE, 'data/ca_sources.json'), 'w'), indent=0)
print([(x['key'], x['count']) for x in by_type['group_by']])
