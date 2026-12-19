# Chart rows for the three charts in the post, built only from saved results (never typed by hand).
# Run after pull_region_papers.py and megapartners.py.
import json
R = json.load(open('../results/region_papers.json'))
NAMES = {'US': 'United States', 'Europe & Central Asia': 'Europe and Central Asia', 'Indo-Pacific': 'Indo-Pacific',
         'Latin America & Caribbean': 'Latin America and Caribbean', 'Africa': 'Africa', 'Middle East': 'Middle East'}
SLUG = {'US': 'us', 'Europe & Central Asia': 'europe', 'Indo-Pacific': 'indopac', 'Latin America & Caribbean': 'latam',
        'Africa': 'africa', 'Middle East': 'mideast'}
# Chart 1: 2025 export share vs share of international articles with a co-author in the region
c1 = [{'region': NAMES[r], 'slug': SLUG[r], 'exports': R['exports_2025'][r], 'research': R['regions'][r]['2025']['pct_intl'],
       'papers': R['regions'][r]['2025']['n']} for r in NAMES]
# Chart 2: the same research share, every year
c2 = [{'year': int(y), 'label': NAMES[r], 'slug': SLUG[r], 'share': v['pct_intl'], 'papers': v['n']}
      for r in NAMES for y, v in R['regions'][r].items()]
LAB = {'ai': 'AI (incl. computer vision)', 'quantum': 'Quantum', 'telecom': 'Telecom and networks', 'space': 'Space and satellite navigation',
       'minerals': 'Critical minerals', 'batteries': 'Batteries', 'energy': 'Energy', 'transport': 'Transportation',
       'food': 'Food and agriculture', 'pharma': 'Pharmaceuticals', 'semis': 'Semiconductors', 'biotech': 'Biotech',
       'fintech': 'Payments and fintech', 'defence': 'Defence studies'}
# Chart 3: the two megapartners (US, China) vs every other country, 2021-2025 pooled, share of Canada's
# internationally co-authored articles in each area (from megapartners.py). Counts under 5 suppressed (None).
M = json.load(open('../results/megapartners.json'))
def pooled(k):
    ys = M[k]['years']
    return {f: sum(ys[str(y)][f] for y in range(2021, 2026)) for f in ys['2025']}
c3 = []
for k, lab in [('all', 'All research')] + list(LAB.items()):
    p = pooled(k)
    c3.append({'area': lab, 'slug': k, 'papers': p['intl'], 'us': p['us'] if p['us'] >= 5 else None,
               'china': p['cn'] if p['cn'] >= 5 else None, 'others': p['others_any'], 'neither': p['others_only'],
               'neither_cnhk': p['others_only_cnhk']})
out = {'chart1': c1, 'chart2': c2, 'chart3': c3}
json.dump(out, open('../results/chart_rows.json', 'w'), indent=1)
for k, v in out.items():
    print(k, len(v), 'rows')
print([ (r['slug'], r['research']) for r in c1])
print([(r['slug'], r['papers'], r['us'], r['china'], r['others'], r['neither']) for r in c3])
