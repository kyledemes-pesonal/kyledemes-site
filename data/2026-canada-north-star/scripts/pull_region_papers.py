# Share of Canada's internationally co-authored articles with at least one co-author in each GAC trade region, 2010-2025.
# A paper with co-authors in several regions counts in each, so the shares add up to more than 100%.
# Denominator: Canadian articles with at least one co-author from another country (countries_distinct_count > 1).
import json
from oa import group
from defs import ART
from regions import REG, EXPORTS_2025
base = f'{ART},publication_year:2010-2025,institutions.country_code:CA'
def by_year(filt):
    return {int(g['key']): g['count'] for g in group(filt, 'publication_year')}
intl = by_year(base + ',countries_distinct_count:>1')
allca = by_year(base)
out = {'intl_articles': intl, 'all_articles': allca, 'regions': {}, 'exports_2025': EXPORTS_2025}
for r, cs in REG.items():
    n = by_year(base + ',institutions.country_code:' + '|'.join(cs))
    out['regions'][r] = {y: {'n': n.get(y, 0), 'pct_intl': round(100 * n.get(y, 0) / intl[y], 3)} for y in sorted(intl)}
    print(f"{r:28s} 2010 {out['regions'][r][2010]['pct_intl']:6.2f}  2020 {out['regions'][r][2020]['pct_intl']:6.2f}  2025 {out['regions'][r][2025]['pct_intl']:6.2f}  (n2025 {n.get(2025)})")
print('international articles', intl[2010], intl[2025], ' all', allca[2010], allca[2025], ' intl share 2025', round(100*intl[2025]/allca[2025],1))
json.dump(out, open('../results/region_papers.json', 'w'), indent=1)
