# Horizon Europe credits per 1,000 articles, Canada vs the US (not associated), 2021 and 2025, same funder IDs as pull_funders.py
import json, re
from oa import count
from defs import ART
HE = re.search(r"HE = \((.*?)\)", open('pull_funders.py').read(), re.S).group(1).replace("'", '').replace('\n', '').replace(' ', '')
out = {}
for cc in ('CA', 'US'):
    for y in (2021, 2025):
        b = f'{ART},publication_year:{y},institutions.country_code:{cc}'
        he, tot = count(b + ',funders.id:' + HE), count(b)
        out[f'{cc}_{y}'] = {'he': he, 'articles': tot, 'per_1000': round(1000 * he / tot, 2)}
        print(cc, y, out[f'{cc}_{y}'])
json.dump(out, open('../results/he_peers.json', 'w'), indent=1)
