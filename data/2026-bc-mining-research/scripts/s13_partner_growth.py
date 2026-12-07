"""Mining research output (U) of BC's main partner countries by period, so partner counts can be read against
each country's own growth. -> results/partner_growth.json (counts only)."""
from union import ugroup
import json, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
out = {}
for cc in ['CN', 'US', 'AU', 'GB', 'CA']:
    yr = ugroup(f'publication_year:2016-2025,authorships.countries:{cc.lower()}', 'publication_year')
    out[cc] = {'p1': sum(v for k, v in yr.items() if k <= '2020'), 'p2': sum(v for k, v in yr.items() if k >= '2021')}
    print(cc, out[cc], flush=True)
json.dump(out, open('../results/partner_growth.json', 'w'), indent=1)
