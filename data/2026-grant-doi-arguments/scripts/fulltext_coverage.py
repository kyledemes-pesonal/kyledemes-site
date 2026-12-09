"""How much of each funder's output OpenAlex holds full text for: the share of the 16 sampled funders' articles and
reviews with full text, the sampled years pooled (2014, 2017, 2020, 2022-2026) and 2025-26. Run 8 Dec 2026.
Output: results/fulltext_coverage.csv"""
import sys, os, csv, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import FUNDERS, HERE, oa
SAMPLED = [s for s in FUNDERS if s not in ('cfi', 'czi', 'dff')]   # the 16 in the full-text sample
rows = []
for s in SAMPLED:
    ids = '|'.join(FUNDERS[s]['oa'])
    r = dict(funder=s)
    for lab, yrs in (('sampled_years', '2014|2017|2020|2022|2023|2024|2025|2026'), ('y2025_26', '2025|2026')):
        base = f'funders.id:{ids},publication_year:{yrs},type:article|review'
        count = lambda flt: oa('works?' + urllib.parse.urlencode({'filter': flt, 'per_page': 1, 'select': 'id'}, safe=':,|'))['meta']['count']
        n, f = count(base), count(base + ',has_fulltext:true')
        r[f'{lab}_works'] = n; r[f'{lab}_fulltext'] = f; r[f'{lab}_pct'] = round(100 * f / n, 1)
    rows.append(r); print(r)
with open(f'{HERE}/results/fulltext_coverage.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
p = [r['sampled_years_pct'] for r in rows]
print('full text covers', min(p), 'to', max(p), '% of each funder\'s papers in the sampled years')
