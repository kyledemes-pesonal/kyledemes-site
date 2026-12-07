"""Where BC stands out: per area (theme), world articles and growth (2021-25 vs 2016-20), BC articles, BC focus
(BC share of the area / BC share of all mining research) overall and in each period, BC top-10% rate (2016-2023),
and how many BC articles in the area have a BC company author. Also BC's share under each part of the definition
alone. Reads results/world_union.json and results/bc_works_union.json -> results/opportunity_union.json."""
import json, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
W = json.load(open('../results/world_union.json'))
B = json.load(open('../works/bc_works_union.json'))['works']
bcids = {o['id'] for o in json.load(open('../results/bc_institutions.json'))}
bw = [w for w in B.values() if 2016 <= w['publication_year'] <= 2025]
wtot = W['parts_y10']['U']
wp1 = sum(v for k, v in W['by_year'].items() if '2016' <= k <= '2020')
wp2 = sum(v for k, v in W['by_year'].items() if '2021' <= k <= '2025')
bp1 = sum(1 for w in bw if w['publication_year'] <= 2020)
bp2 = len(bw) - bp1
base, base1, base2 = len(bw) / wtot, bp1 / wp1, bp2 / wp2


def bc_company(w):
    for a in w['authorships']:
        for i in a['institutions']:
            lin = {x.split('/')[-1] for x in (i.get('lineage') or [])} | {i['id'].split('/')[-1]}
            if i.get('type') == 'company' and lin & bcids:
                return True
    return False


def top10(ws):
    c = [w for w in ws if w['publication_year'] <= 2023]
    hits = sum(1 for w in c if (w.get('citation_normalized_percentile') or {}).get('is_in_top_10_percent'))
    return hits, len(c)


rows = []
for t, d in W['themes'].items():
    ws = [w for w in bw if 'theme:' + t in w.get('_tags', [])]
    p1 = sum(1 for w in ws if w['publication_year'] <= 2020)
    hits, n_c = top10(ws)
    wn = d['p1'] + d['p2']
    rows.append({'theme': t, 'world': wn, 'world_p1': d['p1'], 'world_p2': d['p2'], 'growth': d['p2'] / d['p1'] - 1,
                 'bc': len(ws), 'bc_p1': p1, 'bc_p2': len(ws) - p1, 'bc_share': len(ws) / wn,
                 'focus': (len(ws) / wn) / base,
                 'focus_p1': (p1 / d['p1']) / base1 if d['p1'] else None,
                 'focus_p2': ((len(ws) - p1) / d['p2']) / base2 if d['p2'] else None,
                 'bc_top10_hits': hits, 'bc_top10_n': n_c, 'bc_top10': hits / n_c if n_c else None,
                 'bc_company': sum(1 for w in ws if bc_company(w))})
parts = {}
for lab, key in (('P', 'P'), ('J', 'J')):
    n = sum(1 for w in bw if lab in w['_via'])
    parts[key] = {'bc': n, 'world': W['parts_y10'][key], 'share': n / W['parts_y10'][key]}
nk = sum(1 for w in bw if set(w['_via']) & {'S', 'T'})
parts['keywords'] = {'bc': nk, 'world': W['parts_y10']['K'], 'share': nk / W['parts_y10']['K']}
out = {'world': wtot, 'world_p1': wp1, 'world_p2': wp2, 'world_growth': wp2 / wp1 - 1,
       'bc': len(bw), 'bc_p1': bp1, 'bc_p2': bp2, 'base': base, 'base_p1': base1, 'base_p2': base2,
       'world_top10': W['c_top'] / W['c'], 'parts': parts, 'rows': rows}
json.dump(out, open('../results/opportunity_union.json', 'w'), indent=1)
print(f"BC {len(bw)} / world {wtot} = {100 * base:.2f}%  (2016-20 {100 * base1:.2f}%, 2021-25 {100 * base2:.2f}%)")
print('parts', parts)
for r in sorted(rows, key=lambda r: -r['focus']):
    print(f"{r['theme']:26s} world {r['world']:6d} growth {100 * r['growth']:5.0f}%  BC {r['bc']:4d} ({r['bc_p1']}->{r['bc_p2']})"
          f"  focus {r['focus']:5.2f} ({r['focus_p1'] or 0:.2f}->{r['focus_p2'] or 0:.2f})"
          f"  top10 {r['bc_top10_hits']}/{r['bc_top10_n']}  BC co {r['bc_company']}")
