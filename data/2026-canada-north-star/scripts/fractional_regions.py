# Robustness for the Diversifying section: region shares with each internationally co-authored Canadian article counted
# once and split evenly across its partner countries, so shares add to 100% like exports (2010 and 2025).
# Done in bins of countries_distinct_count: within a bin of k countries, each partner country gets 1/(k-1) of a paper.
# Bins 11-20, 21-50 and 51+ use the bin's average k, so those are approximate.
import json
from oa import group
from defs import ART
from regions import REG
BINS = [(k, k) for k in range(2, 11)] + [(11, 20), (21, 50), (51, 400)]
out = {}
for y in (2010, 2025):
    base = f'{ART},publication_year:{y},institutions.country_code:CA'
    dist = {int(g['key']): g['count'] for g in group(base, 'countries_distinct_count')}
    frac = {r: 0.0 for r in REG}
    for lo, hi in BINS:
        cdc = f'{lo}' if lo == hi else f'{lo}-{hi}'
        bc = {g['key'].split('/')[-1]: g['count'] for g in group(f'{base},countries_distinct_count:{cdc}', 'institutions.country_code')}
        papers = sum(n for k, n in dist.items() if lo <= k <= hi)
        ties = sum(n * (k - 1) for k, n in dist.items() if lo <= k <= hi)
        for r, cs in REG.items():
            frac[r] += sum(bc.get(c, 0) for c in cs) * papers / ties if ties else 0
    F = sum(frac.values())
    out[y] = {r: round(100 * v / F, 1) for r, v in frac.items()}
    print(y, out[y])
json.dump(out, open('../results/fractional_regions.json', 'w'), indent=1)
