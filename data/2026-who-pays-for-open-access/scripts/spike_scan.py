"""Flag CA-country sources whose 2024 article/review count looks inflated (e.g. back issues dated by upload year):
2024 n >= 40 and 2024 n > 3x the 2025 n (2025 n from data/ca_sources_2025.jsonl), plus 2023 n from the API.
Output: spike_scan.json   Run: python3 spike_scan.py"""
import json, os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from oax import get, url
HERE = os.path.dirname(os.path.abspath(__file__))
n = {y: collections.Counter() for y in (2024, 2025)}
ca = collections.Counter(); names = {}
for y in (2024, 2025):
    for l in open(os.path.join(HERE, f'data/ca_sources_{y}.jsonl')):
        w = json.loads(l); n[y][w['src']] += 1; names[w['src']] = w['src_name']
        if y == 2024 and 'CA' in w['countries']: ca[w['src']] += 1
out = []
for s, c in n[2024].most_common():
    if c >= 40 and c > 3 * max(1, n[2025][s]):
        f = f'primary_location.source.id:{s},type:article|review'
        g = get('works', filter=f, group_by='publication_year')
        yrs = {int(x['key']): x['count'] for x in g['group_by'] if str(x['key']).isdigit() and 2019 <= int(x['key']) <= 2025}
        out.append({'src': s, 'name': names[s], 'n2024': c, 'n2025': n[2025][s], 'ca_authored_2024': ca[s], 'by_year_2019_2025': yrs,
                    'url': url('works', filter=f, group_by='publication_year')})
        print(c, n[2025][s], ca[s], names[s], dict(sorted(yrs.items())))
json.dump(out, open(os.path.join(HERE, 'spike_scan.json'), 'w'), indent=1, ensure_ascii=False)
