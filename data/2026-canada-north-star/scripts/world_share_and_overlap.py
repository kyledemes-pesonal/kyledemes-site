# Two context numbers for the Capabilities section, 2021-2025 articles:
#  1. China's share of the world's articles in the batteries and energy areas (any country, whole counting).
#  2. How many Canadian articles fall in both the batteries and transportation areas (battery-management topics sit
#     in both): all Canadian articles, and those with a co-author abroad.
import json
from oa import count
from defs import ART, AREAS
A = {slug: f for slug, _, f in AREAS}
Y = 'publication_year:2021-2025'
out = {}
for k in ('batteries', 'energy'):
    world = count(f'{ART},{Y},{A[k]}')
    cn = count(f'{ART},{Y},{A[k]},institutions.country_code:CN')
    out[f'world_{k}'] = {'articles': world, 'with_cn': cn, 'pct_cn': round(100 * cn / world, 1)}
    print(k, out[f'world_{k}'])
# The two areas filter on different fields (primary_topic.id vs primary_topic.subfield.id), so both can apply at once.
base = f'{ART},{Y},institutions.country_code:CA,{A["batteries"]},{A["transport"]}'
out['ca_batteries_and_transport'] = {'all': count(base), 'intl': count(base + ',countries_distinct_count:>1')}
print('batteries and transport', out['ca_batteries_and_transport'])
json.dump(out, open('../results/world_share_and_overlap.json', 'w'), indent=1)
